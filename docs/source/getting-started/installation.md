# Installation

## Requirements

- Python 3.12 or later
- pip or pipx

## Install with pip

Install EtherLyzer from PyPI:

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux / macOS
:sync: unix

```bash
python3 -m pip install etherlyzer
```

:::

:::{tab-item} Windows
:sync: windows

```powershell
py -m pip install etherlyzer
```

:::

::::

### Upgrading

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux / macOS
:sync: unix

```bash
python3 -m pip install --upgrade etherlyzer
```

:::

:::{tab-item} Windows
:sync: windows

```powershell
py -m pip install --upgrade etherlyzer
```

:::

::::

## Install with pipx

[pipx](https://pipx.pypa.io/) installs Python CLI applications
in isolated virtual environments while making their executables
available on the system PATH.

This installation method is recommended when using EtherLyzer
exclusively as a CLI application.

### Installing pipx

::::{tab-set}
:sync-group: platform

:::{tab-item} Linux / macOS
:sync: unix

**Ubuntu / Debian**

```bash
sudo apt install pipx
pipx ensurepath
```

**Fedora**

```bash
sudo dnf install pipx
pipx ensurepath
```

**macOS (Homebrew)**

```bash
brew install pipx
pipx ensurepath
```

:::

:::{tab-item} Windows
:sync: windows

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
```

:::

::::

Restart your terminal after installing pipx.

For other platforms, refer to the official
[pipx installation guide](https://pipx.pypa.io/stable/how-to/install-pipx.html).

### Installing EtherLyzer

```shell
pipx install etherlyzer
```

Ensure that pipx uses a Python interpreter compatible with
EtherLyzer's minimum Python version.

### Upgrading

```shell
pipx upgrade etherlyzer
```

### Uninstalling

```shell
pipx uninstall etherlyzer
```

## Verification

Verify the installed version:

```shell
etherlyzer --version
```

Alternatively, use the abbreviated option `-v`.

## Developer installation

Development requires Git and Poetry in addition to Python.

Clone the repository and install the development environment:

```bash
git clone https://github.com/blue-hexagon/EtherLyzer
cd EtherLyzer
poetry install
```

Run EtherLyzer inside the Poetry environment:

```bash
poetry run etherlyzer --version
```
