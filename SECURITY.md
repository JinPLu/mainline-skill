# Security

The installer edits files that steer your agents, so it is kept narrow:

- It writes only its own `mainline-discuss` and `mainline-run` skill folders and the block between `<!-- MAINLINE_GLOBAL_START -->` and `<!-- MAINLINE_GLOBAL_END -->` in each host's global instruction file. Text outside the block is kept.
- On install or refresh, it prunes legacy `mainline` and `long-run` directories only when they are verified pristine managed copies (matching `.mainline-sha256`, local release tag, or `.long-run-files.json`) or managed symlinks. Modified, unmarked, or foreign entries are left untouched, and sibling skills such as `clear-eyed-*` are never touched.
- It checks every target before writing. Updates and uninstall protect edited copies with a tree checksum in `.mainline-sha256`. This catches accidental changes and does not authenticate the author. An explicit `--force` install can replace `mainline-discuss` and `mainline-run`.
- A failed write or verification triggers rollback across hosts, including restoring any pruned legacy directories. If restoration fails, inspect the reported `.mainline-*` backup directories before retrying. A cleanup warning after success means the changes are in place. Avoid concurrent updates. Power loss and process termination can interrupt recovery. Replacing a policy file preserves its Unix mode bits but can change ACLs and other metadata.
- It uses only the Python standard library and makes no network requests. `./install.sh doctor` is read-only.

The block in the global instruction file applies to every project on that host. Read [`policy/global.md`](policy/global.md) before you install, and again when you update.

`docs/project/MAINLINE.md` is read by every later session. In a repository that others can write to, review changes to it as you would review code.

To report a security issue, please [open an issue](https://github.com/JinPLu/mainline-skill/issues/new) that says only that you have found one, without the details, and the maintainer will arrange a private channel.
