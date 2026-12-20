# Day 3: GitHub tests every change for you (CI)

**Time:** about 45 minutes · **Before you start:** finish [Day 2](day-02.md)

## Goal

By the end of today:

- Every pull request is tested **by GitHub, on GitHub's own computers**, without you typing anything.
- The pull request shows a green check (safe to merge) or a red X (something broke, and why).
- A broken plan is caught in about **10 seconds**, and the routers never even start.

```text
you push a branch ──► open a pull request ──► GitHub Actions reads .github/workflows/ci.yml
                                                │
                                   job 1: check (make check, no routers)   ~10 s
                                                │ only if job 1 passed
                                   job 2: lab (make up, make test, make down) ~40 s
                                                │
                              ✓ green check  or  ✗ red X on the pull request
```

## Why this matters

On Days 1 and 2 *you* had to remember to run `make check` and `make test`. People forget, especially
at 2 AM. A test that nobody runs protects nothing.

**CI (Continuous Integration)** fixes that: every proposed change is tested automatically, the same way,
every time. Network teams at large companies work like this. No change reaches a real router until a
robot has tried it on practice routers and the tests are green.

It's also fair: the robot runs on a clean, fresh computer each time. If it works there, it isn't just
"works on my laptop".

## New words

- **CI (Continuous Integration):** testing every change automatically as soon as it's proposed.
- **GitHub Actions:** GitHub's built-in robot that runs commands for you. Free for public repos.
- **Workflow:** one recipe for the robot, written in YAML, kept in `.github/workflows/`. Ours is `ci.yml`.
- **Trigger (`on:`):** what starts the workflow. Ours: a pull request, a push to `main`, or a button.
- **Runner:** the fresh computer GitHub lends you for one run (here Ubuntu 24.04). It's wiped afterwards.
- **Job:** a group of steps that runs on one runner. We have 2 jobs: `check` and `lab`.
- **Step:** one command (or one ready-made action) inside a job. Steps run top to bottom.
- **Action (`uses:`):** a ready-made step someone else wrote, like `actions/checkout` (download the code).
- **`needs:`:** "start this job only after that job passed".
- **Status check:** the green check or red X a workflow puts on a pull request.
- **Badge:** the small "CI passing" picture at the top of the README. It shows whether `main` is green.
- **Log:** the full text output of every step, kept on GitHub so you can read why something failed.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What it does |
|------|--------------|
| `.github/workflows/ci.yml` | The workflow: when to run, the 2 jobs and their steps. GitHub finds it by its folder. |
| `README.md` | A CI badge at the top, and a "Read the green check or the red X" section. |

That's it. No test or router file changed today: CI runs **the same `make` commands you already know**.
That's on purpose: if CI runs something different from what you run, you'll get surprises.

## The workflow, line by line

Open `.github/workflows/ci.yml` next to this lesson.

```yaml
name: CI
```

The name you'll see on GitHub, for example `CI / Check the plan (no routers)`.

```yaml
on:
  pull_request:
  push:
    branches: [main]
  workflow_dispatch:
```

The **triggers**. Run when a pull request is opened or gets a new commit, when something lands on
`main` (that keeps the badge honest), and when you press **Run workflow** on the Actions tab.

```yaml
permissions:
  contents: read
```

The robot may read the code, and nothing else. Give tools the least power they need.

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

If you push 2 commits quickly, the run for the older one is cancelled. Only the newest commit matters.
`${{ github.ref }}` is a blank GitHub fills in with the branch, like Jinja2's `{{ }}` on Day 2.

```yaml
jobs:
  check:
    name: Check the plan (no routers)
    runs-on: ubuntu-24.04
    timeout-minutes: 5
```

Job 1. `runs-on` picks the runner. `timeout-minutes` stops a stuck run, so it can't burn time forever.

```yaml
    steps:
      - name: Get the code
        uses: actions/checkout@v4
      - name: Install Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - name: Install the Python packages
        run: pip install -r requirements.txt
      - name: Fast checks of the plan (make check)
        run: make check
```

A fresh runner has nothing on it, so the first steps download the code and install Python and the
packages, exactly like your own setup. `uses:` runs a ready-made action, `run:` runs a shell command.
`@v4` pins the action's version so it doesn't change under you. `cache: pip` keeps downloaded packages
between runs so later runs are faster. The last step is the same `make check` you ran on Day 2.
**If any command fails (exit code not 0), the step turns red and the job stops.**

```yaml
  lab:
    name: Start the routers and test them
    needs: check
```

Job 2. `needs: check` means: wait for `check`, and start **only if it passed**. A plan with r2 on the
wrong subnet will never work, so there's no point spending a minute starting routers.

```yaml
      - name: Install Containerlab
        run: bash -c "$(curl -sL https://get.containerlab.dev)"
      - name: Start the practice routers (make up)
        run: make up
      - name: Show r1's interfaces (handy when a test fails)
        run: sudo docker exec clab-netlab-r1 vtysh -c "show interface brief"
      - name: Let the tests talk to Docker
        run: sudo chmod 666 /var/run/docker.sock
      - name: Run every test (make test)
        run: make test
      - name: Stop the routers (make down)
        if: always()
        run: make down
```

The same commands as your setup guide and Day 1. Two new bits:

- `chmod 666 /var/run/docker.sock` lets the tests (which run as a normal user) ask Docker to run
  `ping` inside the routers. Fine on a runner that's thrown away afterwards; don't do this on a shared
  computer.
- `if: always()` runs `make down` even when a test failed. Normally a failed step skips everything
  after it, and the routers would be left running.

## Steps

### 1. Get today's code

```bash
git fetch                         # get the latest from GitHub
git switch day-03                 # the repo exactly as it was at the end of Day 3
```

You'll see the new file `.github/workflows/ci.yml`. Nothing to install today.

### 2. Watch CI on GitHub

1. Open the repo on GitHub and click the **Actions** tab.
2. Click the newest **CI** run. You'll see 2 boxes joined by a line: **Check the plan (no routers)**
   then **Start the routers and test them**. The line is `needs:`.
3. Click a box, then any step, to read its log. In **Fast checks of the plan** you should see:

   ```text
   all 2 configs match network.yml
   ...
   ======================= 5 passed, 2 deselected in 0.06s ========================
   ```

   and in **Run every test (make test)**:

   ```text
   tests/test_day01_ping.py::test_ping[r1-10.0.12.2] PASSED
   tests/test_day01_ping.py::test_ping[r2-10.0.12.1] PASSED
   ...
   ============================== 7 passed in 4.26s ===============================
   ```

On our run the `check` job took about **10 seconds** and the `lab` job about **40 seconds**.

**If this fails:**

- *No Actions tab, or "Workflows aren't being run on this forked repository":* on your own copy (fork),
  open **Actions** and click **I understand my workflows, go ahead and enable them**.
- *A step is red at "Install Containerlab" or "Start the practice routers":* usually a download hiccup.
  Open the run and click **Re-run failed jobs**.
- *`toomanyrequests` while pulling `frrouting/frr`:* Docker Hub limits downloads. Re-run in a few minutes.

### 3. Propose a change and watch the green check

```bash
git switch -c day03-practice
```

Change something harmless in `network.yml`, for example r1's description `link to r2` to
`cable to r2`, then:

```bash
make render        # update the configs from the plan
make check         # quick check on your computer first
git add .
git commit -m "Rename r1's link description"
git push -u origin day03-practice
```

On GitHub, click **Compare & pull request**, then **Create pull request**. Scroll down: within a few
seconds you'll see

```text
○ CI / Check the plan (no routers)            In progress
```

and about a minute later both lines green:

```text
✓ CI / Check the plan (no routers)            Successful in 10s
✓ CI / Start the routers and test them        Successful in 41s
```

That's the whole point of today: you didn't run a single test yourself.

## Try it yourself: break it on purpose

1. **The 2 AM typo, caught by the robot.** On the same branch, set r2's `ip: 10.0.12.2/24` to
   `ip: 10.0.13.2/24` in `network.yml`, then `make render`, commit and `git push`.
   GitHub tests the new commit by itself. After about 10 seconds:

   ```text
   ✗ CI / Check the plan (no routers)            Failing after 10s
   ○ CI / Start the routers and test them        Skipped
   ```

   Click **Details**, then the red step **Fast checks of the plan (make check)**. Near the bottom:

   ```text
   AssertionError: r1:eth1 is in 10.0.12.0/24 but r2:eth1 is in 10.0.13.0/24: they're cabled together, so they must share one subnet
   ```

   Notice `lab` says **Skipped**: thanks to `needs: check`, no router was started for a plan that
   can't work.

2. **Forgot to render.** Put the IP back in `network.yml` but *don't* run `make render`. Commit and push.
   CI fails with `These configs don't match network.yml. Run 'make render'`. The robot catches what you
   forgot.

3. **Fix it.** Run `make render`, commit, push. Both lines turn green again. Then close the pull request
   without merging (it was practice) with **Close pull request**.

**Extra challenge:** in `ci.yml`, remove `if: always()` from the last step on a practice branch and push a
change that makes a ping test fail. In the log, `make down` now shows as skipped. Why is that bad on a
real CI server? (Put `if: always()` back afterwards.)

## Check questions

1. Which folder must the workflow file be in for GitHub to find it?
2. What's the difference between a job and a step?
3. Why does the `lab` job have `needs: check`?
4. You push a commit with r2 on the wrong subnet. Which job fails, and what happens to the other one?
5. Why does CI run `make check` and `make test` instead of its own, different commands?
6. What does `if: always()` do on the last step?

<details>
<summary>Answers</summary>

1. `.github/workflows/` at the top of the repo.
2. A job is a group of steps that runs on its own fresh runner. A step is one command or action inside
   a job; steps run in order.
3. So the routers only start when the plan is valid. A broken plan fails in about 10 seconds and saves
   about a minute of starting routers that can't work.
4. `check` fails (the subnet test). `lab` is skipped and never starts.
5. So that a green run on GitHub means the same thing as a green run on your computer. One set of
   commands, no surprises.
6. It runs `make down` even if an earlier step failed, so the routers are always cleaned up.

</details>

## How Day 3 was saved in Git

Branch `day-03`, small commits, one pull request:

```text
ci: run plan checks and the router lab on every pull request
docs(readme): add CI badge and how to read the checks on a pull request
docs: add Day 3 lesson and update glossary, CHANGELOG and PLAN
```

This time the pull request tested **itself**: the moment it was opened, the new `ci.yml` ran on it,
so the green check you see on the Day 3 pull request is CI checking its own arrival.

Before opening it, the workflow was also run once with a broken plan (r2 on `10.0.13.2`) to make sure
the red X really appears. A test you've never seen fail might not be testing anything.

**Homework:** after Day 3 is merged, tag it:
`git tag -a day-03-done -m "Day 3: CI on every pull request"` then `git push origin day-03-done`.

## Next: Day 4

Our routers can reach each other's cable addresses, but not each other's loopbacks (`1.1.1.1` and
`2.2.2.2`): nobody has told them those exist. On Day 4 they learn it themselves with **OSPF**, a routing
protocol, and new tests check that OSPF is up and the routes are there. CI will run those tests on the
Day 4 pull request automatically.
