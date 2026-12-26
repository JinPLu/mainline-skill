# Security

The installer edits files that steer your agents, so it is kept narrow:

- It writes only its own `mainline` skill folder and the block between `<!-- MAINLINE_GLOBAL_START -->` and `<!-- MAINLINE_GLOBAL_END -->` in each host's global instruction file. Text outside the block is kept.
- It checks every target before writing. Updates and uninstall protect edited copies with a local checksum. For older copies, the current source or a matching local release tag establishes the original text. This catches accidental changes and does not authenticate the author. An explicit `--force` install can replace the entire skill folder.
- It uses only the Python standard library and makes no network requests. `./install.sh doctor` is read-only.

The block in the global instruction file applies to every project on that host. Read [`policy/global.md`](policy/global.md) before you install, and again when you update.

`docs/project/MAINLINE.md` is read by every later session. In a repository that others can write to, review changes to it as you would review code.

To report a security issue, please [open an issue](https://github.com/JinPLu/mainline-skill/issues/new) that says only that you have found one, without the details, and the maintainer will arrange a private channel.
