# DevOps and Cloud Basics

## Git workflow

- Create small focused commits.
- Use branches for isolated changes.
- Rebase or merge according to team policy.
- Review pull requests for correctness, clarity, and tests.
- Keep secrets and generated files out of the repository.
- Resolve conflicts by understanding both changes, not by blindly choosing one side.

## Linux basics

- Files and permissions are managed with commands such as `ls`, `chmod`, and `chown`.
- Processes can be inspected with `ps`, `top`, and `lsof`.
- Logs are often viewed with `tail`, `less`, or `journalctl`.
- Pipes connect command output to another command.
- Environment variables configure processes without hardcoding values.

## Docker

- Images are immutable templates.
- Containers are running instances of images.
- A Dockerfile defines build steps.
- Layers improve caching when stable steps appear first.
- Volumes persist data outside a container.
- Port mappings expose container services.
- Keep images small and avoid storing secrets in them.

## CI/CD

- Continuous integration runs tests and checks on every change.
- Continuous delivery prepares deployable artifacts.
- Continuous deployment releases automatically after checks pass.
- Pipelines should fail clearly and produce useful logs.
- Rollback plans are required for risky releases.

## Cloud concepts

- Compute runs applications.
- Object storage stores files and artifacts.
- Managed databases reduce operational work.
- Autoscaling adds or removes capacity.
- Availability zones reduce single-location failure risk.
- Cost, security, observability, and vendor lock-in are important trade-offs.
