/* zoho-command-center 3.8.0 (items 35, 38): an exact backup on a cPanel host, before any live file or database change.
Run it inside the lead's signed-in cPanel tab: paste this file's text into the browser tool's JavaScript run on that
page, ending with one call, e.g.
  await zccBackup({task: "ABC1-T8", user: "<cPanel user named in the plan>",
                   files: ["public_html/.htaccess", "public_html/wp-content/themes/x/footer.php"], db: "<db, optional>"})
What it does:
1. Reads the account the page is signed in to; not `user`: it stops and writes nothing.
2. Makes ~/aiims-backups/<task>/<YYYYMMDD-HHMMSS>/ (outside the web root), with each file's folders under it.
3. Copies each file there on the server (API2 Fileman fileop copy: the bytes are not touched). Never a backup through
   get_file_content or a File Manager save: they can change the file (charset, line endings).
4. The database, when named: cPanel's getsqlbackup download, uploaded into the same folder (UAPI upload_files).
5. Compares each copy's size with the original (UAPI list_files).
A task, path or database name that could leave the backup folder ("..", a slash in the task) stops it
first. It returns {ok, account, dir, lines}: one "Pass|Fail | <what> | <evidence>" line each, for checks.md. It never returns
file contents or the page's session token. A folder in `files` is copied whole; its sizes are not compared.
Its calls are the ones real tasks used by hand (API2 mkdir and fileop copy, getsqlbackup, upload_files); the script
itself was first tested against a mocked cPanel (tests/test_release_8a.py), so its first live run is its live proof. */
async function zccBackup(opts) {
  const o = opts || {};
  const lines = [];
  const done = (account, dir) => ({ok: lines.length > 0 && lines.every(l => l.startsWith("Pass | ")), account, dir, lines});
  const fail = (what, why) => lines.push("Fail | " + what + " | " + why);
  const sess = (location.pathname.match(/^\/cpsess\d+/) || [""])[0];
  if (!sess) { fail("page", "not a signed-in cPanel page: nothing written"); return done(null, null); }
  if (!o.task || !o.user || !((o.files && o.files.length) || o.db)) {
    fail("options", "needs task, user and files or db: nothing written"); return done(null, null);
  }
  const bad = [String(o.task)].concat(o.files || []).filter((x, i) =>
    (i === 0 && !/^[A-Za-z0-9._-]+$/.test(x)) || String(x).split("/").includes(".."));
  if (bad.length || (o.db && !/^[A-Za-z0-9_]+$/.test(o.db))) {
    fail("options", "a task, path or database name that could leave the backup folder (" +
      bad.concat(o.db && !/^[A-Za-z0-9_]+$/.test(o.db) ? [o.db] : []).join(", ") + "): nothing written");
    return done(null, null);
  }
  const base = location.origin + sess;
  const uapi = async (mod, fn, params, init) => {
    const q = new URLSearchParams(params || {}).toString();
    const r = await fetch(base + "/execute/" + mod + "/" + fn + (q ? "?" + q : ""),
                          Object.assign({credentials: "same-origin"}, init || {}));
    return r.json();
  };
  const api2 = async (mod, fn, params) => {
    const q = new URLSearchParams(Object.assign({cpanel_jsonapi_user: o.user, cpanel_jsonapi_apiversion: "2",
      cpanel_jsonapi_module: mod, cpanel_jsonapi_func: fn}, params)).toString();
    const j = await (await fetch(base + "/json-api/cpanel?" + q, {credentials: "same-origin"})).json();
    const c = (j && j.cpanelresult) || {};
    const row = (c.data && c.data[0]) || {};
    const ok = !!(c.event && Number(c.event.result) === 1 && !c.error && Number(row.result) !== 0);
    return {ok, error: c.error || row.reason || ""};
  };

  // 1. the right account (item 35)
  let me = null;
  try { me = await uapi("Variables", "get_user_information"); } catch (e) { me = null; }
  const info = (me && me.data) || {};
  if (!info.user) { fail("account", "could not read the signed-in account: nothing written"); return done(null, null); }
  if (info.user !== o.user) {
    fail("account", "the page is signed in to " + info.user + ", not " + o.user + ": nothing written");
    return done(info.user, null);
  }
  lines.push("Pass | account | signed in to " + info.user + (info.domain ? " (" + info.domain + ")" : ""));

  // 2. the backup folder
  const home = info.home || "/home/" + info.user;
  const t = new Date(), p2 = n => String(n).padStart(2, "0");
  const stamp = "" + t.getFullYear() + p2(t.getMonth() + 1) + p2(t.getDate()) + "-" + p2(t.getHours()) +
    p2(t.getMinutes()) + p2(t.getSeconds());
  const dir = home + "/aiims-backups/" + o.task + "/" + stamp;
  const made = new Set();
  const mkdirs = async target => {
    let cur = home;
    for (const part of target.slice(home.length + 1).split("/").filter(Boolean)) {
      const next = cur + "/" + part;
      if (!made.has(next)) {
        const r = await api2("Fileman", "mkdir", {path: cur, name: part});
        if (!r.ok && !/exist/i.test(r.error)) throw new Error("mkdir " + next + " refused: " + r.error);
        made.add(next);
      }
      cur = next;
    }
  };
  const entry = async (folder, name) => {
    const j = await uapi("Fileman", "list_files", {dir: folder, types: "file|dir", show_hidden: "1"});
    const hit = ((j && j.data) || []).find(f => f.file === name);
    return hit ? {size: Number(hit.size), type: hit.type} : null;
  };
  try { await mkdirs(dir); } catch (e) { fail("backup folder", String(e.message || e)); return done(info.user, dir); }

  // 3 and 5. each file, copied on the server and compared
  for (const f of (o.files || [])) {
    const src = f.startsWith("/") ? f : home + "/" + f.replace(/^\.?\//, "");
    const rel = src.startsWith(home + "/") ? src.slice(home.length + 1) : src.replace(/^\//, "");
    const parts = rel.split("/"), name = parts.pop();
    const destDir = parts.length ? dir + "/" + parts.join("/") : dir;
    try {
      const before = await entry(src.slice(0, src.length - name.length - 1), name);
      if (!before) { fail(f, "not found"); continue; }
      await mkdirs(destDir);
      const r = await api2("Fileman", "fileop", {op: "copy", sourcefiles: src, destfiles: destDir, doubledecode: "0"});
      if (!r.ok) { fail(f, "copy refused: " + r.error); continue; }
      const after = await entry(destDir, name);
      if (!after) fail(f, "no copy in " + destDir);
      else if (before.type === "dir") lines.push("Pass | " + f + " | folder copied to " + destDir + " (sizes not compared)");
      else if (after.size === before.size) lines.push("Pass | " + f + " | " + before.size + " = " + after.size + " bytes in " + destDir);
      else fail(f, before.size + " != " + after.size + " bytes in " + destDir);
    } catch (e) { fail(f, String(e.message || e)); }
  }

  // 4 and 5. the database
  if (o.db) {
    const file = o.db + ".sql.gz";
    try {
      const r = await fetch(base + "/getsqlbackup/" + encodeURIComponent(file), {credentials: "same-origin"});
      const blob = await r.blob();
      if (!r.ok || !blob.size) throw new Error("download failed (" + r.status + ")");
      const form = new FormData();
      form.append("dir", dir);
      form.append("overwrite", "0");
      form.append("file-1", blob, file);
      const up = await uapi("Fileman", "upload_files", null, {method: "POST", body: form});
      if (!up || Number(up.status) !== 1) throw new Error("upload refused: " + ((up && up.errors) || []).join("; "));
      const after = await entry(dir, file);
      if (after && after.size === blob.size) lines.push("Pass | database " + o.db + " | " + blob.size + " = " + after.size + " bytes in " + dir);
      else fail("database " + o.db, blob.size + " != " + (after ? after.size : "no file") + " bytes in " + dir);
    } catch (e) { fail("database " + o.db, String(e.message || e)); }
  }
  return done(info.user, dir);
}
if (typeof module !== "undefined") module.exports = {zccBackup};
