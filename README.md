# always-running-fake-arm

A Viam module with one model: a fake arm that always reports it is moving.

Anything that waits for a machine's actuators to go idle never sees a machine with this arm as idle. It was written
to keep a simulation sandbox from being torn down by its idle timer.

## Model viam-labs:always-running-fake-arm:arm

A one-joint fake arm. `IsMoving` is always `true`, including after `Stop`. Moves are accepted and only remembered:
`GetJointPositions` and `GetEndPosition` return the last commanded values. It has no attributes.

```json
{
  "modules": [
    {
      "type": "registry",
      "name": "always-running-fake-arm",
      "module_id": "viam-labs:always-running-fake-arm",
      "version": "latest"
    }
  ],
  "components": [
    {
      "name": "always-running-fake-arm",
      "api": "rdk:component:arm",
      "model": "viam-labs:always-running-fake-arm:arm",
      "attributes": {}
    }
  ]
}
```

Remove the component to let the machine read as idle again.

## Build

`./build.sh` makes `dist/archive.tar.gz`, a single-file PyInstaller binary plus `meta.json`. It needs `uv`, which
`setup.sh` installs if it is missing.

`./run.sh` runs the module from source, for use as a local module's `executable_path`.
