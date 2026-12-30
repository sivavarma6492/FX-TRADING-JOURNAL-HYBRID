# Publish to your GitHub project

Use your existing repository, preserving its commit history. Do not put personal journal database or credentials on GitHub. Keep the repo private until you have reviewed its contents and the rights to redistribute legacy assets, binaries and dependencies.

## Existing repository (recommended)
1. Back up any project files and personal trading data.
2. In VS Code, clone your existing GitHub repository using its current HTTPS URL or open its existing local checkout.
3. Extract this bundle. Copy the contents of FX-Trading-Journal into the checkout, including hidden .gitignore, .gitattributes and .github; do not copy a .git directory. Do not delete your existing history or unrelated working files.
4. Review, stage and commit:
    git status
    git add .
    git diff --cached --stat
    git diff --cached --name-only
    git commit -m "Hybrid 7.2.1: standalone desktop and Android workspace"
    git push
   If git reports an upstream branch, use git push -u origin main only if main is your intended branch. If it reports a conflict, resolve it rather than force pushing.
5. Check the README and Actions on GitHub. To generate a runnable Windows source ZIP or an unsigned Android package, run the corresponding Windows or Android workflow manually from Actions.

## Brand-new empty repository only
    git init -b main
    git add .
    git diff --cached --name-only
    git commit -m "FX Trading Journal Hybrid 7.2.1"
    git remote add origin YOUR_REPOSITORY_HTTPS_URL
    git push -u origin main

Never push local .venv, node_modules, real trade databases, provider tokens, .env, browser profiles or APK signing keys. Gitignore does not untrack files already committed. If old repo history contains real secrets, do not make it public; rotate those secrets and treat prior commits as sensitive. Use a separate encrypted backup for your journal data, not GitHub.
