# Day 7: A diagram of the lab, a guide, and tests that keep the docs correct

**Time:** about 45 minutes · **Before you start:** finish [Day 6](day-06.md)

## Goal

By the end of today:

- The README opens with a **diagram of the whole lab**, drawn by GitHub from a few lines of text.
- A one-page [start-to-end guide](../guide.md) takes anyone from a fresh clone to green tests, and one change through a pull request.
- Every lesson starts from that day's **snapshot branch**, so its output matches what you see.
- 4 new tests check the **docs** themselves: no broken links, every lesson in the course map, every lesson complete,
  and the diagram still matches the plan. The suite grows from 41 tests to **45**.

No change to the network today. The lab is finished; today makes the repo easy to understand.

## Why this matters

A repo is read far more often than it's written. Teammates read it before changing anything. Someone on call reads it
at 3 AM. And when you share your GitHub, a hiring manager reads the README for about a minute and decides.

Docs have the same problem as hand-typed router configs: they drift. Someone renames a file and a link breaks. Someone
changes an address in the plan and the diagram still shows the old one. Nobody notices, because nothing fails.

The fix is the one this whole course is about: **treat it as code**. The diagram is text in the README, so it's in
Git, reviewed in pull requests, and has history. And tests check the docs against the repo, so "the diagram is out of
date" becomes a red X on the pull request, like "the subnet is wrong".

## New words

- **Markdown:** the simple text format of every `.md` file here. `# Title`, `**bold**`, `[link](file.md)`. GitHub shows it formatted.
- **README:** the file GitHub shows on a repo's front page. The first thing anyone reads.
- **Mermaid:** a way to draw diagrams from text. GitHub draws any ` ```mermaid ` block in Markdown as a picture.
- **Diagram as code:** a diagram written as text, so it lives in Git like the code, instead of a picture someone has to redraw.
- **Docs as code:** docs kept in the repo, changed through pull requests, and checked by tests.
- **Relative link:** a link to another file in the repo, like `docs/setup.md`, instead of a web address.
- **Broken link:** a link to a file that doesn't exist (any more).
- **Regular expression (regex):** a pattern for finding text. `\[[^\]]*\]\(([^)\s]+)\)` finds Markdown links.
- **Snapshot branch:** a branch kept as a record of the repo at one moment. Here: `day-01` to `day-07`.
- **Fork:** your own copy of someone else's repo on GitHub, to try changes without touching theirs.

All terms are also in the [glossary](../glossary.md).

## What's new in the files

| File | What changed |
|------|--------------|
| `README.md` | Now in the order a first-time reader needs: what it is, what you'll learn, the lab diagram, the problem, a quick start, then the course. |
| `docs/guide.md` | New: start to end on one page, with expected output, and one change (a new host) through a pull request. |
| `docs/lessons/day-01.md` to `day-06.md` | Step 1 now switches to that day's branch (`git switch day-04`) instead of `main`. |
| `tests/test_day07_docs.py` | 4 offline tests on the docs. |
| `docs/glossary.md`, `CHANGELOG.md`, `PLAN.md` | Updated as every day. |

### Why the lessons now switch branches

Each lesson was written on the day it was built, and its expected output is what the lab printed *that day*. But
later days changed the network: since Day 5, r1 reaches `2.2.2.2` over BGP, so on `main` Day 4's
`show ip route` shows `B>*` where the lesson shows `O>*`. A beginner would think something is broken.

Every day's branch was kept, so the fix is one line at the top of each lesson:

```bash
git fetch
git switch day-04     # the repo exactly as it was at the end of Day 4
```

`git switch main` brings you back to the finished course.

## Steps

### 1. Get today's code

```bash
git fetch
git switch day-07     # the repo exactly as it was at the end of Day 7
```

### 2. See the diagram

Open the repo's page on GitHub: the diagram is right under "The lab you'll build". Now open `README.md` in your
editor and find the block that starts with ` ```mermaid `:

```text
flowchart TB
    subgraph AS65001["AS 65001"]
        r1["r1 (router)<br/>loopback 1.1.1.1"]
    end
    ...
    sw1["sw1 (switch)"]
    h10["h10 (host)<br/>10.0.10.10<br/>VLAN 10 users"]
    ...
    r1 ---|"eth1 10.0.12.1 to eth1 10.0.12.2<br/>OSPF area 0 and eBGP"| r2
    sw1 ---|"eth2, access VLAN 10"| h10
```

How to read it:

- `flowchart TB`: a diagram of boxes and lines, top to bottom.
- `r1["..."]`: a box with the id `r1` and the label in quotes. `<br/>` starts a new line in the label.
- `subgraph AS65001["AS 65001"] ... end`: a frame around boxes, here one per BGP network.
- `r1 ---|"label"| r2`: a line between two boxes, with a label on it.

To try changes and see the picture right away, paste the block into [mermaid.live](https://mermaid.live), a free
online editor. VS Code also shows Mermaid in its Markdown preview with the "Markdown Preview Mermaid Support" extension.

### 3. Read the guide

Open [docs/guide.md](../guide.md). It's the whole course as commands and expected output, in 7 short steps.
If you've done Days 1 to 6, nothing in it is new: it's the page to come back to, and the page to send someone
who wants to try your project.

### 4. Run the tests

```bash
make check
```

```text
all 6 generated files match network.yml
...
tests/test_day07_docs.py::test_every_link_to_a_file_in_the_repo_works PASSED
tests/test_day07_docs.py::test_course_map_links_every_lesson PASSED
tests/test_day07_docs.py::test_every_lesson_has_the_standard_parts PASSED
tests/test_day07_docs.py::test_diagram_shows_every_box_in_the_plan PASSED

====================== 23 passed, 22 deselected in 0.13s =======================
```

23 offline tests now (19 before + 4). With the lab up, `make test` runs all **45**.

### How the docs tests work

| Test | What it reads | What it checks |
|------|---------------|----------------|
| every link works | every `.md` file: README, PLAN, CHANGELOG, `docs/` | each `[words](file)` link points to a file that exists. Web links and examples inside code are skipped. |
| course map links every lesson | the README and `docs/lessons/` | every `day-NN.md` on disk is linked from the course map |
| every lesson has the standard parts | each lesson | Goal, New words, Steps, Try it yourself, Check questions, How Day N was saved in Git |
| diagram shows every box in the plan | the ` ```mermaid ` block and `network.yml` | every router, switch and host name, every address, AS number and VLAN in the plan appears in the diagram |

The last one is the interesting one. It doesn't draw the diagram for you (a human still decides how it should look),
but it makes sure the picture and the plan can't disagree without a test going red.

Like the plan tests, they're plain Python: read a file, look for something, `assert`. The link test finds links with a
regular expression, `\[[^\]]*\]\(([^)\s]+)\)`, which means: `[`, any text, `](`, then the link target up to `)`.

## Try it yourself: break it on purpose

1. **Change the plan, forget the diagram.** In `network.yml`, change h20's address from `10.0.20.10/24` to
   `10.0.20.20/24`. `make render`, then `make check`:

   ```text
   AssertionError: The README diagram doesn't show 10.0.20.20 from network.yml. Update the ```mermaid block in README.md
   1 failed, 22 passed, 22 deselected in 0.13s
   ```

   Every network test is happy: `10.0.20.20` is a fine address in VLAN 20. Only the docs test notices that the
   README now tells readers something false. Fix it by changing the address in the diagram too.

2. **Rename a lesson.** `mv docs/lessons/day-03.md docs/lessons/day-3.md`, then `make check`:

   ```text
   AssertionError: Broken links:
     README.md links to docs/lessons/day-03.md, which doesn't exist
     docs/guide.md links to lessons/day-03.md, which doesn't exist
     docs/lessons/day-04.md links to day-03.md, which doesn't exist
   AssertionError: Lessons missing from the README course map: ['day-3.md']
   2 failed, 21 passed, 22 deselected in 0.12s
   ```

   One rename, three broken links in three files. That's exactly the kind of thing nobody notices by reading.

3. **Push it and let CI catch it.** On a practice branch, commit the address change from number 1 (after
   `make render`) and open a pull request. The `check` job goes red with the diagram message, and the `lab` job is skipped.

Put everything back with `git restore network.yml lab/configs`, `mv docs/lessons/day-3.md docs/lessons/day-03.md`.

**Extra challenge:** draw your own change. Do the guide's "add h11" change, then add h11 to the diagram: a box
`h11["h11 (host)<br/>10.0.10.11<br/>VLAN 10 users"]` and a line `sw1 ---|"eth4, access VLAN 10"| h11`.
Before you add it, `make check` should fail with "doesn't show h11, 10.0.10.11". After, it passes. Check the
picture on mermaid.live.

## Check questions

1. Why is a diagram written in Mermaid better for this repo than a picture file made in a drawing program?
2. The diagram test passes. Does that mean the diagram is a good diagram?
3. In break-it number 1, the network tests all passed. Why is a wrong README still worth a red X?
4. Why do lessons now start with `git switch day-04` instead of `git switch main`?
5. What does the link test skip, and why?
6. You add a Day 9 lesson file but forget the course map. Which test fails?

<details>
<summary>Answers</summary>

1. It's text, so it's in Git: you can see who changed what and why, review changes in a pull request, and a test can
   read it. A picture file can't be diffed or checked, and someone has to redraw it by hand.
2. No. It only means every box and address from the plan is in it. Whether it's clear and well laid out is still a
   human's job, for example in pull request review.
3. People act on docs. A reader who's told h20 is `10.0.20.10` will ping the wrong address and think the network is
   broken. Wrong docs cost time just like a wrong config.
4. Later days changed the network, so `main` no longer prints what an earlier lesson shows. Each day's branch is the
   repo exactly as it was that day.
5. Web links (`http`, `https`), links to a heading on the same page (`#...`), and anything inside code, which is an
   example, not a real link. Checking web links needs the internet and would fail when a site is slow, which would make
   the test flaky (Day 1).
6. `test_course_map_links_every_lesson`.

</details>

## How Day 7 was saved in Git

Branch `day-07`, small commits, one pull request:

```text
docs(lessons): start each lesson from that day's snapshot branch
docs(readme): add a diagram of the lab, what you'll learn, a quick start and the start-to-end guide
docs: add Day 7 lesson and update glossary, CHANGELOG and PLAN
test: check links, the course map, lesson parts and the diagram against the plan
```

A docs-only day still goes through a branch, a pull request and CI, like any other change. The diagram was also
checked on GitHub's own page for the branch, to make sure GitHub draws it.

**Homework:** after Day 7 is merged, tag it:
`git tag -a day-07-done -m "Day 7: diagram and guide"` then `git push origin day-07-done`.

## Next: Day 8

The last day puts it all together. You'll open a pull request with a realistic bad change, the kind that causes
outages, and watch the pipeline block it: the red X, the exact reason, and the fix that turns it green. That pull
request stays open in the repo as a live demo anyone can look at.
