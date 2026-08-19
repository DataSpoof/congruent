# CI/CD Pipeline Documentation

Comprehensive guide to the automated CI/CD pipeline for the Congruent application using GitHub Actions.

## Overview

The CI/CD pipeline automates:
- ✅ Testing across multiple Python versions and OS
- ✅ Code quality checks (linting, type checking, security)
- ✅ Coverage reporting and tracking
- ✅ Building and releasing Docker images
- ✅ Nightly comprehensive testing
- ✅ Pull request validation
- ✅ Documentation generation and publishing

## Workflows

### 1. Tests Workflow (`tests.yml`)

**Triggers:** Push to master/main/develop, Pull requests

**Jobs:**
- **test** — Runs test suite across multiple environments
  - OS: Ubuntu, Windows, macOS
  - Python versions: 3.9, 3.10, 3.11, 3.12
  - Pytest with coverage
  - Codecov integration
- **test-summary** — Aggregates test results

**Output:**
- Test results in CI logs
- Coverage reports to Codecov
- Build status badge

**Time:** ~5 minutes per matrix combination

### 2. Code Quality Workflow (`code-quality.yml`)

**Triggers:** Push to master/main/develop, Pull requests

**Jobs:**
- **lint** — Code style and formatting
  - Black (code formatter)
  - isort (import sorting)
  - flake8 (style guide)
  - pylint (static analysis)
- **type-check** — Type checking with mypy
- **security** — Security scanning
  - Bandit (security audit)
  - Safety (dependency vulnerabilities)
- **dependency-check** — Dependency analysis
  - pip-audit
  - License compliance

**Output:**
- Code style violations (non-blocking)
- Security findings
- Dependency reports

**Time:** ~3 minutes

### 3. Coverage Workflow (`coverage.yml`)

**Triggers:** Push to master/main, Pull requests

**Jobs:**
- Generate coverage reports
- Upload to Codecov
- Comment on PRs with coverage metrics
- Create coverage badge
- Archive HTML report

**Output:**
- Coverage percentage
- PR comments with delta
- Coverage badge artifact
- HTML coverage report

**Artifacts Retained:** 30 days

### 4. Build Workflow (`build.yml`)

**Triggers:** Push to master/main, Tags

**Jobs:**
- **build** — Create distribution packages
  - Python wheel and sdist
- **validate** — Validate distribution
  - twine check
- **docker** — Build Docker image
  - Multi-platform build
  - Push to Docker Hub (on tag)
  - Push to GitHub Container Registry (on tag)
- **release** — Create GitHub release (on tag)

**Output:**
- Build artifacts
- Docker image tags
- GitHub release

**Artifacts Retained:** 30 days

### 5. Nightly Workflow (`nightly.yml`)

**Triggers:** Daily at 2:00 AM UTC (cron), Manual trigger

**Jobs:**
- **nightly-test** — Full test suite run
- **nightly-security** — Comprehensive security scan
  - Bandit full analysis
  - pip-audit vulnerability check
  - Safety check
- **nightly-performance** — Performance benchmarks
- **nightly-integration** — Integration tests with services
  - PostgreSQL service
- **nightly-report** — Summary report

**Output:**
- Test results
- Security findings
- Performance benchmarks
- Nightly report

### 6. PR Checks Workflow (`pr-checks.yml`)

**Triggers:** Pull requests (opened, synchronize, reopened)

**Jobs:**
- **pr-title** — Validate conventional commit format
- **size-check** — PR size validation
  - Warn if > 500 additions
  - Fail if > 1000 additions
- **files-changed** — Track changed files
- **conflicts** — Check for merge conflicts
- **dependencies** — Validate dependencies
- **license-check** — License compliance
- **summary** — Create validation summary comment

**Output:**
- PR comments with feedback
- Size warnings
- Validation status

### 7. Documentation Workflow (`docs.yml`)

**Triggers:** Push to master/main (docs changes), Pull requests

**Jobs:**
- **validate-docs** — Markdown and link validation
- **build-docs** — Compile documentation
- **api-docs** — Generate API documentation with pdoc
- **spelling** — Spell checking
- **test-examples** — Test code examples
- **sync-readme** — Verify documentation completeness
- **publish-docs** — Deploy to GitHub Pages

**Output:**
- Documentation artifacts
- API documentation
- GitHub Pages deployment

## GitHub Secrets Required

Add these secrets to your GitHub repository (Settings → Secrets and variables):

```
DOCKER_USERNAME       # Docker Hub username
DOCKER_PASSWORD       # Docker Hub access token
GITHUB_TOKEN          # Auto-generated (for release creation)
```

Optional:
```
CODECOV_TOKEN         # For Codecov integration
SLACK_WEBHOOK         # For Slack notifications
```

## Configuration

### Branch Protection Rules

For `master` branch, enable:
- ✅ Require status checks to pass
  - tests (all)
  - code-quality (all)
  - coverage
- ✅ Require branches to be up to date
- ✅ Dismiss stale PR approvals
- ✅ Require CODEOWNERS review

### Environment Variables

Create a `.env.github` file for GitHub Actions:

```bash
# .env.github
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
COVERAGE_THRESHOLD=80
```

## Docker Support

### Build Locally

```bash
docker build -t congruent:latest .
```

### Push to Registry

```bash
docker tag congruent:latest docker.io/username/congruent:latest
docker push docker.io/username/congruent:latest
```

### Docker Compose

```bash
docker-compose up -d
docker-compose logs -f web
docker-compose down
```

### Docker Health Check

```bash
docker ps  # Should show "healthy" status
```

## Running Workflows Manually

### Trigger Nightly Tests

```bash
# Via GitHub CLI
gh workflow run nightly.yml

# Via GitHub UI
Actions → Nightly Tests → Run workflow
```

### Trigger PR Checks

PR checks run automatically on PR creation/update.

## Monitoring & Notifications

### GitHub Actions Dashboard

View all workflow runs:
1. Go to repository → Actions
2. Select workflow to view history
3. Click run to see details

### Status Badges

Add to README.md:

```markdown
[![Tests](https://github.com/DataSpoof/congruent/workflows/Tests/badge.svg)](https://github.com/DataSpoof/congruent/actions/workflows/tests.yml)
[![Code Quality](https://github.com/DataSpoof/congruent/workflows/Code%20Quality/badge.svg)](https://github.com/DataSpoof/congruent/actions/workflows/code-quality.yml)
[![Coverage](https://codecov.io/gh/DataSpoof/congruent/branch/master/graph/badge.svg)](https://codecov.io/gh/DataSpoof/congruent)
```

### Slack Notifications

Add Slack webhook to workflow:

```yaml
- name: Notify Slack
  if: failure()
  uses: slackapi/slack-github-action@v1
  with:
    webhook-url: ${{ secrets.SLACK_WEBHOOK }}
    payload: |
      {
        "text": "Workflow ${{ github.workflow }} failed in ${{ github.repository }}"
      }
```

## Troubleshooting

### Tests Fail in CI but Pass Locally

**Causes:**
- Different Python version
- Missing environment variable
- Path issues (especially on Windows)

**Solution:**
- Check Python version in workflow
- Set environment variables in .github/workflows/*.yml
- Use cross-platform paths in code

### Coverage Not Uploading

**Cause:** Codecov token not set or network issue

**Solution:**
- Add `CODECOV_TOKEN` to repository secrets
- Check Codecov status in workflow output
- Verify coverage.xml is generated

### Docker Build Fails

**Cause:** Missing requirements or Dockerfile issue

**Solution:**
- Test `docker build .` locally
- Check Dockerfile syntax
- Verify all dependencies in requirements.txt

### PR Checks Taking Too Long

**Cause:** Too many matrix combinations or slow tests

**Solution:**
- Reduce Python versions in matrix
- Mark slow tests with `@pytest.mark.slow`
- Increase workflow timeout

### Workflow Not Triggering

**Causes:**
- Branch name doesn't match
- Event type not configured
- Workflow syntax error

**Solution:**
- Check branch names in `on.branches`
- Verify event type (push, pull_request, schedule)
- Run workflow syntax checker: `act` (local runner)

## Performance Optimization

### Parallel Jobs

Workflows run jobs in parallel to reduce total time:

```yaml
needs: [test, code-quality]  # Wait for both before running
```

### Caching Dependencies

Workflows cache pip dependencies:

```yaml
- uses: actions/setup-python@v4
  with:
    cache: 'pip'  # Auto-cache requirements
```

### Matrix Strategy

Reduce matrix to necessary combinations:

```yaml
strategy:
  matrix:
    python-version: ['3.11']  # Single version for speed
    os: [ubuntu-latest]       # Single OS
```

## Best Practices

### Do's ✅

- ✅ Run tests on every push
- ✅ Check code quality before merging
- ✅ Track coverage over time
- ✅ Run nightly comprehensive tests
- ✅ Document all deployment steps
- ✅ Use semantic versioning for releases
- ✅ Archive artifacts for 30+ days
- ✅ Set status checks on main branch

### Don'ts ❌

- ❌ Store secrets in code
- ❌ Skip tests for certain branches
- ❌ Ignore security warnings
- ❌ Deploy without tests passing
- ❌ Keep workflows running >15 minutes
- ❌ Deploy directly to production without approval
- ❌ Commit sensitive files

## CI/CD Flow Diagram

```
Push to GitHub
    ↓
├─→ Tests (multiple OS/Python)
├─→ Code Quality (lint, type, security)
├─→ Coverage Report
└─→ PR Checks (if PR)
    ↓
All Pass? ──No→ Notify & Stop
    ├─Yes→ Build Docker Image
         ├─→ Validate Build
         └─→ Push to Registry
    ↓
Tag Push? ──Yes→ Create GitHub Release
         └─→ Create Release Notes
```

## Integration with External Services

### Codecov

Coverage reports auto-upload to Codecov:
- PR comments with coverage delta
- Coverage badge
- Historical tracking

### Docker Hub

Images pushed to registry on tag:
- `docker.io/username/congruent:v1.0.0`
- `docker.io/username/congruent:latest`

### GitHub Pages

Documentation deployed to:
- `https://username.github.io/congruent/`

## Local Testing

### Test Workflow Locally

Install `act`:

```bash
# macOS
brew install act

# Windows
scoop install act

# Run workflows locally
act -j test
act -j code-quality
act -j build
```

### Simulate PR Checks

```bash
act pull_request
```

## Scheduled Maintenance

### Weekly
- Review test results
- Check for flaky tests
- Monitor performance metrics

### Monthly
- Update dependencies
- Review security findings
- Analyze coverage trends
- Clean up old artifacts

### Quarterly
- Update Python versions
- Review workflow configuration
- Plan infrastructure improvements

## Future Enhancements

- [ ] Add performance benchmarking
- [ ] Implement automated deployment to staging
- [ ] Add load testing workflows
- [ ] Integrate with project management
- [ ] Add accessibility testing
- [ ] Implement gradual rollout to production
- [ ] Add feature flag management
- [ ] Implement automated rollback on failure

## Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [GitHub Actions Marketplace](https://github.com/marketplace?type=actions)
- [Workflow Syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)
- [Act - Local Testing](https://github.com/nektos/act)
- [Codecov Integration](https://docs.codecov.io/docs)

## Support

For issues with CI/CD:
1. Check workflow logs on GitHub Actions tab
2. Run workflows locally with `act`
3. Review troubleshooting section
4. Check GitHub Actions documentation
5. Open issue with workflow logs

---

**Last Updated:** 2024
**Status:** Production Ready
**Maintenance:** Actively Maintained
