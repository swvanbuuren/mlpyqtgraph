# mlpyqtgraph

mlpyqtgraph enables [matplotlib](https://matplotlib.org/)-like plotting with
[pyqtgraph](https://github.com/pyqtgraph/pyqtgraph) in existing python programs.
It relies on [pqthreads](https://github.com/swvanbuuren/pqthreads) to separate mlpyqtgraph's plotting functionality from the existing python program, by separating them in different `Qthread`s.

Checkout the [documentation's
introduction](https://swvanbuuren.github.io/mlpyqtgraph/introduction/) for more
background information.

## Getting started

### Installation

First, install mlpyqtgraph like any other python package using `pip`:

``` bash
pip install mlpyqtgraph
```

Detailed installation instructions are found in the
[documentation](https://swvanbuuren.github.io/mlpyqtgraph/installation/).

### Usage

To use mlpyqtgraph, decorate your main function with mlpyqtgraph's `plotter`
decorator. This diverts the existing python program into a dedicated thread,
while using the main thread solely for plotting with pyqtgraph.

Now you can use mlpyqtgraph's plot functionalities inside your decorated
function. A python program that shows a very basic plot could look like this:

```python
import mlpyqtgraph as mpg

@mpg.plotter
def main():
    """ Minimal mlpyqtgraph example """
    mpg.plot(range(5), (1, 3, 2, 0, 5))

if __name__ == '__main__':
    main()
```

## Examples

Please refer to the [examples](/examples) for a few applications of mlpyqtgraph.

## Documentation

Check out the [documentation](https://swvanbuuren.github.io/mlpyqtgraph/)!
Please note that it's currently still under construction.

## Development

Only [mise](https://mise.jdx.dev/installing-mise.html) is installed by hand; it
installs the other tools, and [uv](https://docs.astral.sh/uv/) installs Python
and the packages:

```bash
mise trust && mise install
mise run setup    # environment and git hooks
mise run check    # checks, tests and documentation, the same as CI
```

`mise tasks` lists all tasks. Commit messages follow [Conventional
Commits](https://www.conventionalcommits.org/): after a merge to `master`, CI
derives the next version from them, updates the [changelog](CHANGELOG.md) and
publishes the release. [AGENTS.md](AGENTS.md) describes the architecture and the
rules for contributions, for people and AI agents alike.

## License

An MIT style license applies for mlpyqtgraph, see the [LICENSE](LICENSE) file
for more details.
