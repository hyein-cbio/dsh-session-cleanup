// Test-only preload. Only the explicit negative control refuses operations.
const fs = require("node:fs");
const { syncBuiltinESMExports } = require("node:module");
const { resolve } = require("node:path");

const targets = new Set(JSON.parse(process.env.DSH_COMPAT_DELETE_TARGETS));
const quitFile = process.env.DSH_COMPAT_QUIT_TARGETS;
const deny = process.env.DSH_COMPAT_INJECT_DENIAL === "1";
function currentTargets() {
  // The adopted ID is unknown at startup. Python publishes the file atomically
  // before confirming quit, without restarting the process under test.
  if (quitFile && fs.existsSync(quitFile)) {
    return new Set([...targets, ...JSON.parse(fs.readFileSync(quitFile, "utf8"))]);
  }
  return targets;
}
function refuse(operation) {
  throw Object.assign(new Error("synthetic refusal: " + operation), { code: "EACCES" });
}
const trace = process.env.DSH_COMPAT_DELETE_TRACE;
const workspace = process.env.DSH_COMPAT_DELETE_WORKSPACE;
const cwd = fs.realpathSync(process.env.DSH_COMPAT_CWD);
const childProcess = require("node:child_process");
const originalSpawn = childProcess.spawn;
const trashCommands = new Set(["trash", "trash-put", "gio", "kioclient5", "kioclient", "osascript"]);

function workspaceDirectory(row, tables) {
  // Harness 0.3 records store `path`. Harness 0.4 stores the main directory on
  // the environment's first resource. Keep the cwd match either way.
  if (typeof row.path === "string" && row.path) return row.path;
  const environments = tables.environments || {};
  const environment = typeof row.defaultEnvironmentId === "string"
    ? environments[row.defaultEnvironmentId]
    : undefined;
  const resources = environment && Array.isArray(environment.resources) ? environment.resources : [];
  const first = resources[0];
  return first && typeof first.path === "string" ? first.path : "";
}

function record(event, target, operation) {
  const data = JSON.parse(fs.readFileSync(workspace, "utf8"));
  const tables = data.tables || {};
  const ids = [];
  for (const row of Object.values(tables.workspaces || {})) {
    const directory = workspaceDirectory(row, tables);
    if (directory && fs.existsSync(directory) && fs.realpathSync(directory) === cwd) {
      ids.push(...(row.sessionIds || []));
    }
  }
  fs.appendFileSync(trace, JSON.stringify({
    event, target, operation, exists: fs.existsSync(target), ids,
  }) + "\n");
}

for (const name of ["rmSync", "renameSync"]) {
  const original = fs[name];
  fs[name] = function (target, ...args) {
    // The plugin passes absolute string paths. Leave unrelated calls alone.
    const observed = typeof target === "string" && currentTargets().has(resolve(target));
    if (observed) record("before-delete", resolve(target), name);
    try {
      if (observed && deny) refuse(name);
      return original.call(this, target, ...args);
    } finally {
      if (observed) record("after-delete", resolve(target), name);
    }
  };
}

childProcess.spawn = function (command, args, ...rest) {
  const observed = trashCommands.has(command) && Array.isArray(args)
    ? [...currentTargets()].filter(target => args.some(arg => typeof arg === "string" && (arg === target || arg.includes(JSON.stringify(target)))))
    : [];
  if (observed.length === 0) return originalSpawn.call(this, command, args, ...rest);
  for (const target of observed) record("before-delete", target, command);
  let child;
  try {
    if (deny) refuse(command);
    child = originalSpawn.call(this, command, args, ...rest);
  } catch (error) {
    for (const target of observed) record("after-delete", target, command);
    throw error;
  }
  // The runner may continue to the next provider on error, before close.
  // Register first so evidence is complete before either plugin handler runs.
  let completed = false;
  const finish = () => {
    if (completed) return;
    completed = true;
    for (const target of observed) record("after-delete", target, command);
  };
  child.once("error", finish);
  child.once("close", finish);
  return child;
};
// The packed plugin uses ESM named imports from fs and child_process.
syncBuiltinESMExports();
