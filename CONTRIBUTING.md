# Contributing to Tezos RPI BLS signer

Thank you for your interest in contributing to this project! This is an open
source initiative to build and maintain a hardware device for securely signing
Tezos consensus operations. Whether you're contributing code, reporting issues,
improving documentation, or sharing ideas, we appreciate your help.

---

## Table of Contents

- [How to Contribute](#how-to-contribute)
- [Reporting Issues](#reporting-issues)
- [Submitting Changes](#submitting-changes)
- [Security and Disclosure](#security-and-disclosure)
- [License](#license)

---

## How to Contribute

1. **Fork the repository** and clone it locally:
   ```bash
   git clone https://github.com/your-username/tezos-rpi-bls-signer.git
   cd tezos-rpi-bls-signer
   ```

2. Create a new branch for your change:
   ```
   git checkout -b feature/your-feature-name
   ```

3. Make your changes. Be sure to test and document as appropriate.

4. Commit with a clear message:
   ```
   git commit -m "Add feature X to improve Y"
   ```

5. Push your branch and open a Pull Request (PR) against the main branch.


## Reporting Issues

Found a bug or have a feature request? Open an issue!

Please include:

- A clear title and description
- Steps to reproduce (if applicable)
- Logs, screenshots, or error messages
- Environment info (OS, hardware version, etc.)

Security-related issues should NOT be reported in public issues. See [Security and Disclosure](#security-and-disclosure).


## Submitting Changes

Before submitting a PR:

- Make sure your code is linted:
  ```
    black .                    # For Python
    shellcheck your-script.sh  # For Bash
   ```
- Ensure your changes don’t break existing functionality

- Document new behavior in README.md or other relevant files

PRs will be reviewed and may require changes before merging.


## Security and Disclosure

If you discover a security vulnerability:

- Do not open a public issue.

- Contact us directly at [contact@nomadic-labs.com]

- We will respond promptly and coordinate a responsible disclosure process


## License

By contributing, you agree that your contributions will be licensed under the MIT License.

See [LICENSE](LICENSE) for details.




We’re building this for the Tezos ecosystem and open hardware/software security. Thanks again for your support!
