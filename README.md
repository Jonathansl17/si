# si

Spring Initializr from the terminal. Run `si` in any folder and it asks for
every option the [start.spring.io](https://start.spring.io) form offers, then
creates the project right there.

Options are read live from the Initializr API, so new Spring Boot versions,
Java versions and dependencies show up without updating `si`.

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/Jonathansl17/si/main/install.sh | sh
```

Requires `python3` (3.10+) and [`fzf`](https://github.com/junegunn/fzf) for
interactive mode (0.53 or newer). Running the installer again updates to the latest version.

## Usage

```sh
si                 # interactive: creates ./<artifact>
si --here          # interactive: generates into the current directory
```

It asks exactly what the start.spring.io form shows: Project, Language,
Spring Boot, Group, Artifact, Package name, Packaging, Configuration, Java and
Dependencies, then shows a summary to confirm. Every prompt starts on the
form's default: menus highlight it and text fields come pre-filled, ready to
edit. Name and Description are not on the form, so they are flag-only.

Dependencies are a fuzzy search: type `jpa`, press TAB to add it, type
`postgres`, TAB, and ENTER when done. Only dependencies compatible with the
chosen Spring Boot version are listed, and the bottom pane shows each one's
description. Marked dependencies move to the top of the list, in the
order you added them, so you always see what is selected.

| Key | Action |
| --- | --- |
| `q` | Back to the previous question. In text fields, clear the value and enter `q`; in Dependencies, only while the search is empty (marked dependencies are kept) |
| `↑` `↓` / `j` `k` | Move through options |
| `ENTER` | Select / keep the default |
| `TAB` | Add or remove a dependency |
| `ESC` / `Ctrl-C` | Cancel |

### Existing projects

Run `si` inside a Maven or Gradle project (`pom.xml`, `build.gradle` or
`build.gradle.kts`, in its folder or any parent) and it skips the form: it
goes straight to the Dependencies screen, with the project's current
dependencies already marked. Mark new ones with TAB, unmark the ones to drop,
and press ENTER: the build file is edited in place.

Changes mirror what start.spring.io would generate, so companions come and go
with the dependency that needs them (test starters, BOM imports such as
`spring-cloud-dependencies` and their version property). Everything else stays
exactly as written, including comments, formatting and dependencies added by
hand. In Gradle builds the `plugins { }` entries are edited too (GraalVM
native, Hibernate); other blocks a dependency needs (`configurations`,
`hibernate`, Maven's `<build>`) are not applied, and `si` lists them so you
can edit them yourself. Dependencies declared through a version catalog
(`libs.…`) are not recognised.

Outside a project, `si` also looks in the subfolders. One project found is
edited straight away; with several, a menu asks which one to edit, or offers
to create a new project instead.

Pass `--new` to create a new project even when standing inside one.

### Non-interactive

Any option passed as a flag is not asked. `-y` skips every prompt and uses
defaults for the rest:

```sh
si -y -t maven-project -j 21 -c yaml -g com.acme -a orders \
   -d web,data-jpa,postgresql,lombok,validation
```

| Flag | Option |
| --- | --- |
| `-t, --type` | `maven-project`, `gradle-project`, `gradle-project-kotlin`, `maven-build`, `gradle-build` |
| `-l, --language` | `java`, `kotlin`, `groovy` |
| `-b, --boot` | Spring Boot version id |
| `-g, --group` / `-a, --artifact` | Maven coordinates |
| `-n, --name` / `--description` | Project name and description |
| `-p, --package` | Base package (defaults to group + artifact) |
| `--packaging` | `jar`, `war` |
| `-c, --config` | `properties`, `yaml` |
| `-j, --java` | Java version |
| `--project-version` | Project version |
| `-d, --deps` | Comma-separated dependency ids |
| `--list-deps` | Print dependency ids for the chosen Boot version |
| `--new` | Create a project even inside an existing one |

`SI_SERVICE_URL` points `si` at a self-hosted Initializr.

## Development

```sh
python3 -m unittest discover -s tests -t .
```

## License

[MIT](LICENSE)
