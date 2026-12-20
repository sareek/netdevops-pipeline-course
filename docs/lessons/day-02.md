# Day 2: One plan file writes every router config

**Time:** about 45 minutes · **Before you start:** finish [Day 1](day-01.md)

## Goal

By the end of today:

- One file, `network.yml`, holds every router setting (the **plan**).
- A script turns the plan into each router's `frr.conf` automatically.
- 5 new tests check the plan in about 1 second, **before any router starts**.

```text
network.yml  ──►  scripts/render.py + templates/frr.conf.j2  ──►  lab/configs/r1/frr.conf
 (the plan)              (the machine that fills blanks)           lab/configs/r2/frr.conf
```

## Why this matters

On Day 1 each router's IP address was typed by hand into its own file. That's fine for 2 routers.
With 50 routers it means 50 files to edit, and 50 chances for the 2 AM typo.

Real network teams keep one **source of truth**: a single place that says what the network should
look like. Everything else (router configs, tests, diagrams) is generated from it. Change one line in
the plan, and every config that depends on it updates.

Today's other big idea: **check the plan before you touch a router.** If r2's address is on the wrong
subnet, you can tell from the plan alone. No need to start routers and wait for a ping to fail.

## New words

- **Source of truth:** the one file that's always right. Here, `network.yml`.
- **YAML:** a plain-text format for settings. `key: value` lines, and indentation (2 spaces) shows what
  belongs to what. In `network.yml`, `ip: 10.0.12.1/24` belongs to `eth1`, which belongs to `r1`.
- **Template:** a config with blanks in it. `hostname {{ name }}` has one blank, `{{ name }}`.
- **Jinja2:** the Python tool that fills a template's blanks. `{{ ... }}` is a blank to fill,
  `{% for ... %}` repeats a block (once per interface).
- **Render:** filling in a template to get the final text. "Render the configs" = run the script.
- **Dictionary:** how Python holds YAML once it's read: labels and values, like
  `{"r1": {"loopback": "1.1.1.1/32"}}`.
- **Offline test:** a test that needs no routers. It checks files only, so it takes about 1 second.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What it does |
|------|--------------|
| `network.yml` | The plan: each router's loopback and interfaces (IP + description), plus the list of links. |
| `templates/frr.conf.j2` | The router config with blanks. Same shape as Day 1's `frr.conf`. |
| `scripts/render.py` | Reads the plan, fills the template once per router, writes `lab/configs/<router>/frr.conf`. With `--check` it only compares. |
| `lab/configs/*/frr.conf` | Now generated. The only change from Day 1 is a 2-line "Generated, don't edit by hand" note at the top. |
| `tests/test_day02_plan.py` | 5 offline tests of the plan. |
| `tests/test_day01_ping.py` | Now builds its ping list from the plan's links instead of a typed list. |
| `pytest.ini` | pytest settings: where to find `render.py`, and the `lab` label for tests that need routers. |
| `Makefile` | New `make render` and `make check`. `make up` now renders first. |
| `requirements.txt` | Adds PyYAML (reads YAML) and Jinja2 (fills templates). |

Here's r1 in the plan:

```yaml
r1:
  loopback: 1.1.1.1/32
  interfaces:
    eth1:
      ip: 10.0.12.1/24
      description: link to r2
```

And the part of the template that uses it:

```jinja
{% for ifname, intf in router.interfaces.items() %}
interface {{ ifname }}
 description {{ intf.description }}
 ip address {{ intf.ip }}
!
{% endfor %}
```

The `for` loop runs once per interface. For r1 that's once, with `ifname = eth1` and
`intf.ip = 10.0.12.1/24`, giving:

```text
interface eth1
 description link to r2
 ip address 10.0.12.1/24
!
```

## Steps

Run these in the course folder, with `(.venv)` in your prompt.

### 1. Get today's code and the 2 new Python packages

```bash
git fetch                         # get the latest from GitHub
git switch day-02                 # the repo exactly as it was at the end of Day 2
pip install -r requirements.txt   # installs PyYAML and Jinja2
```

**If this fails:** `externally-managed-environment` means the `.venv` isn't active. Run
`source .venv/bin/activate` and try again.

### 2. Render the configs

```bash
make render
```

Expected output:

```text
python3 scripts/render.py
wrote lab/configs/r1/frr.conf
wrote lab/configs/r2/frr.conf
```

Then ask Git whether anything changed:

```bash
git status
```

You should see `nothing to commit, working tree clean`. The script wrote exactly what's already saved,
which proves the plan and the configs agree.

### 3. Run the fast checks (no routers needed)

```bash
make check
```

Expected output (about 1 second):

```text
all 2 configs match network.yml
tests/test_day02_plan.py::test_every_ip_is_valid PASSED
tests/test_day02_plan.py::test_no_ip_is_used_twice PASSED
tests/test_day02_plan.py::test_both_ends_of_a_link_are_on_the_same_subnet PASSED
tests/test_day02_plan.py::test_links_match_the_lab_topology PASSED
tests/test_day02_plan.py::test_configs_on_disk_match_the_plan PASSED
======================= 5 passed, 2 deselected in 0.06s ========================
```

`2 deselected` means the 2 ping tests were skipped on purpose: they carry the `lab` label and
`make check` runs only tests without it.

What each test protects you from:

| Test | Catches |
|------|---------|
| `test_every_ip_is_valid` | `10.0.12.300/24` (300 is more than 255) |
| `test_no_ip_is_used_twice` | r1 and r2 both set to `10.0.12.1` |
| `test_both_ends_of_a_link_are_on_the_same_subnet` | the 2 AM typo: r2 on `10.0.13.2/24` |
| `test_links_match_the_lab_topology` | a cable in the plan that isn't in the lab (or the other way round) |
| `test_configs_on_disk_match_the_plan` | someone edited `frr.conf` by hand, or forgot `make render` |

### 4. Start the lab and run everything

```bash
make up      # renders, then starts r1 and r2
make test    # all 7 tests: 5 plan checks + 2 pings
make down
```

Expected end of `make test`: `7 passed`.

## Try it yourself: break it on purpose

Each of these takes under a minute, because no router has to start.

1. **The 2 AM typo.** In `network.yml`, change r2's `ip: 10.0.12.2/24` to `ip: 10.0.13.2/24`.
   Run `make render`, then `make check`. You should see:

   ```text
   AssertionError: r1:eth1 is in 10.0.12.0/24 but r2:eth1 is in 10.0.13.0/24: they're cabled together, so they must share one subnet
   ```

   On Day 1 you needed both routers running and about a minute of failed pings to find this.
   Now it takes about 1 second.

2. **The hand edit.** Put the plan back (`git restore network.yml`, then `make render`). Now open
   `lab/configs/r2/frr.conf` and change `10.0.12.2/24` to `10.0.12.9/24` by hand. Run `make check`:

   ```text
   These configs don't match network.yml. Run 'make render':
     lab/configs/r2/frr.conf
   ```

   The plan wins. Run `make render` and your hand edit is replaced.

3. **The duplicate.** Set r2's IP to `10.0.12.1/24` (same as r1), `make render`, `make check`:

   ```text
   AssertionError: 10.0.12.1 is on both r1:eth1 and r2:eth1
   ```

4. **The impossible address.** Set r2's IP to `10.0.12.300/24` and run `make check`. This time pytest
   shows `ERROR` instead of `FAILED`, with `'10.0.12.300/24' does not appear to be an IPv4 or IPv6
   interface`. ERROR means the tests couldn't even start, because the plan itself can't be read as
   addresses.

When you're done: `git restore network.yml lab/configs` puts everything back.

**Extra challenge:** change r1's loopback to `11.11.11.11/32` in the plan only. Run `make render` and
`git diff`. Notice that one plan edit changed the config file for you.

## Check questions

1. Which file do you edit to change r2's IP address, and which command updates its config?
2. What does `{{ intf.ip }}` mean in the template?
3. Why can `make check` run without any routers?
4. You edit `lab/configs/r1/frr.conf` by hand and run `make check`. What happens, and why is that good?
5. The plan has 1 link. How many ping tests run? How many would run with 3 links?

<details>
<summary>Answers</summary>

1. `network.yml`, then `make render` (or `make up`, which renders first).
2. A blank that Jinja2 fills with the `ip` value of the current interface, for example `10.0.12.1/24`.
3. Its tests only read files (the plan, the templates, the configs). Nothing talks to a router.
4. It fails with "configs don't match network.yml". Good, because a hand edit would be silently lost
   the next time someone renders, or would leave the plan lying about the network.
5. 2 (one each way). With 3 links: 6.

</details>

## How Day 2 was saved in Git

Same workflow as Day 1: branch `day-02`, small commits, one pull request. The commits, in order:

```text
feat(plan): add network.yml as the single source of truth for router settings
feat(render): generate frr.conf from network.yml with a Jinja2 template
chore(lab): regenerate r1 and r2 configs from the plan
test: check the plan offline and build ping checks from its links
chore(make): add render and check targets; up renders first
docs: add Day 2 lesson and update README, glossary, CHANGELOG and PLAN
```

Notice the third commit: it changed **generated** files only. Keeping "change the generator" and
"regenerate the output" in separate commits makes each one easy to review.

To see exactly what one commit changed: `git show a71cc36` (use the short code from
`git log --oneline`).

**Homework:** after Day 2 is merged, tag it like you did Day 1:
`git tag -a day-02-done -m "Day 2: plan file and templates"` then `git push origin day-02-done`.

## Next: Day 3

Right now *you* have to remember to run `make check` and `make test`. On Day 3, **GitHub Actions**
runs them on GitHub's own machines every time a pull request is opened or updated, and shows a green
check or a red X on the pull request. That's **CI** (continuous integration), the heart of the pipeline.
