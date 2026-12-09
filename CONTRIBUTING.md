# Contributing

## Code style

- POSIX shell: `shfmt -w` on all `.sh` scripts.
- Python 3.12+: `ruff format` on all `.py` files.
- JavaScript: `prettier --write` on all `.js` files.

## Testing

Run the test script:

```bash
bash tests/test.sh
```

The script tests:

- Dry-run mode (no writes)
- Write with wrong token (refused)
- Write with correct token (success)
- Poller validation (good/bad envelopes)
- Dispatcher and reply-return fixtures

## Pull request checklist

- [ ] All tests pass (`bash tests/test.sh`)
- [ ] No `/Users/` paths in code or comments
- [ ] No fleet bot ids, Salem, Yo-Mama, or tokens
- [ ] License header present in new files
- [ ] README updated if behavior changed

## Commit messages

- `feat: ` for new features
- `fix: ` for bug fixes
- `docs: ` for documentation
- `test: ` for test changes
- `refactor: ` for non-behavior changes

## Release

Releases are cut by the maintainer. The version is in `VERSION` and in the README first screen.
