gh extension install github/gh-actions-lock
gh skill install github/gh-actions-lock
gh extension install https://github.com/github/gh-actions-lock
gh skill install https://github.com/github/gh-actions-lock
gh extension upgrade actions-lock
# start
gh actions-lock            # onboard or fix: pin every resolvable action and write actions.lock
git add .github/workflows/ # check into source
