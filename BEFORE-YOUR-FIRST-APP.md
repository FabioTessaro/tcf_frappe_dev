# Before your first app

Your **platform** is the list of what gets built and released together. That list
is the file `platform/platform.lock`. Today it holds only Frappe. This guide
covers what to set up before you put your first app on it.

| Step | When you need it |
|---|---|
| [1. Let the robot propose updates](#1-let-the-robot-propose-updates) | Recommended |
| [2. Let the build read private apps](#2-let-the-build-read-private-apps) | Only for private app repositories |
| [3. Get the app ready](#3-get-the-app-ready) | Always |
| [4. Add the app](#4-add-the-app) | Always |
| [5. Accept Frappe's known weaknesses](#5-accept-frappes-known-weaknesses) | With the core app |

## Words used here

- **Repository:** one project on GitHub. Each app has its own, and so does the
  platform.
- **Tag:** a name such as `v0.1.0` stuck on one exact version of the code.
- **Pull request:** a proposed change that you look at before accepting it.
- **CI:** the automatic checks GitHub runs on your code. Green means they passed.
- **Token:** a password made for a program, limited to what you allow.
- **Secret:** the locked box in a repository's settings where a token is kept.

## 1. Let the robot propose updates

**What it is.** Renovate is a robot that runs every Monday. When it sees a new tag
on one of your apps, it opens a pull request that updates the platform's list.
You still decide whether to accept it.

**Without it** nothing breaks. You edit the version numbers yourself.

**How to switch it on:**

1. Open <https://github.com/settings/personal-access-tokens/new>.
2. Give the token a name, such as `renovate`, and an expiry date. Note the date:
   the robot stops working when the token expires.
3. Under **Repository access**, choose **All repositories**.
4. Under **Repository permissions**, set:
   - **Read and write:** Commit statuses, Contents, Issues, Pull requests,
     Workflows;
   - **Read-only:** Dependabot alerts.
5. Create the token and copy it. GitHub shows it only once.
6. Store it in the platform repository. The command asks you to paste it:

   ```bash
   gh secret set RENOVATE_TOKEN --repo <owner>/<platform-repository>
   ```

The robot works on **every** repository of your account, not only the platform.

## 2. Let the build read private apps

**What it is.** To build the platform, GitHub downloads each app. It cannot open
your other private repositories unless you give it a token.

**Skip this** if your app repositories are public.

**How:**

1. Create another token on the same page, with **All repositories** and only
   **Contents: Read-only**.
2. Store it in the platform repository, and in each private app repository:

   ```bash
   gh secret set APPS_READ_TOKEN --repo <owner>/<repository>
   ```

A public platform repository shows the names and addresses of the apps on its
list to anyone, even when the apps themselves are private.

## 3. Get the app ready

An app may join only when it is finished enough to release:

- its file `docs/conformance.md` lists **no open rules** (the to-do list of what
  the app still lacks is empty);
- its CI is green on `main`;
- you have tagged that version:

  ```bash
  git switch main && git pull
  git tag v0.1.0 && git push origin v0.1.0
  ```

A newly created app starts with a list of open rules, so expect this step to take
real development work. The core app has the longest list.

## 4. Add the app

From the `platform` folder (the development container works):

```bash
just add-app <app> v0.1.0 --dry-run   # only checks, changes nothing
just add-app <app> v0.1.0             # opens the pull request
```

If the app is not ready, the command says why and changes nothing. Otherwise it
opens a pull request. **It never accepts it for you.** Add the core app before
the apps that need it.

You do this once per app. Later versions arrive from the robot of step 1.

## 5. Accept Frappe's known weaknesses

**What it is.** A scanner checks the built platform for known security
weaknesses. Some are inside Frappe itself, and only the Frappe project can fix
them.

- **While no core app is listed,** the scanner shows them and lets you through.
- **Once the core app is listed,** it stops the build until you have written down
  that you accept them.

**How,** before merging the pull request that adds the core app. This needs
Docker, so run it on your computer, **not** in the development container, from
the `platform` folder, on the branch of that pull request:

```bash
just ci-image-build            # once: prepares the tools
just build-image               # builds the platform
just accept-upstream-vulns     # writes the list to .trivyignore.yaml
git diff                       # read what you are accepting
git commit -am "chore: accept upstream vulnerabilities"
git push
```

If your apps are private, first run `export APPS_READ_TOKEN=<token>`.

When reading the list, check that nothing in it was brought in by your own apps:
those are yours to fix, not to accept.

The acceptance lasts **45 days**. Then the build fails again, on purpose. Update
Frappe if a newer version fixes the problems, otherwise repeat the commands above
in a new pull request.

## What to expect afterwards

With no apps, the platform's tests are skipped. They start with the first app, so
the first run may find problems that were already there. One to keep in mind:
`pip` was removed from the built platform, and no test has run against it yet.

## More detail

- [Adding a feature app](https://github.com/FabioTessaro/tcf_platform/blob/main/guide/80-playbooks/new-feature-app.md)
- [How the checks work](https://github.com/FabioTessaro/tcf_platform/blob/main/guide/50-delivery/501-ci.md)
- `platform/docs/adr/0003-upstream-vulnerabilities.md`
