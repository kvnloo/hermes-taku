# Hermes Taku

**Pre-release: no tools yet.** This standalone Hermes Agent plugin is an
installable package for future read-only Taku OS diagnostics. It is not listed
in the Hermes Plugin Catalog or endorsed by Nous Research or Taku OS.

## What runs and what it stores

The plugin registers no tools or hooks. It does not read its reserved settings,
run `adb`, contact devices, read credentials, make network requests, write data,
or send telemetry. It has no runtime dependencies. Hermes itself fetches the
repository during install and stores the checkout and its install metadata.

This pre-release does not protect the owner's screen. The planned focus guard
is advisory, not a security boundary. It would inspect only supported terminal
commands and would miss actions inside scripts or through other tools. The
absence of a warning would not mean an action is safe or authorized.

## Inspect the pre-release

Run this from a shell with Hermes installed. Replace `COMMIT_SHA` with the
full 40-character SHA of the revision you reviewed. This uses a disposable
Hermes home and leaves the plugin disabled.

```sh
scratch_home=$(mktemp -d)
HERMES_HOME="$scratch_home" hermes plugins install https://github.com/kvnloo/hermes-taku --ref COMMIT_SHA --no-enable
HERMES_HOME="$scratch_home" hermes plugins list
```

The manifest's runtime floor is Hermes Agent 0.20.1. To run the development
checks, use a newer Hermes version with `plugins validate --install-deps` and
Python with `ruamel.yaml` available:

```sh
python -B run_tests.py
hermes plugins validate . --install-deps
```

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE) for packaging and design references.
