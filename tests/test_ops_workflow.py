"""The rules of the workflows that would fail silently. Read as text: no YAML package is needed."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / '.github/workflows/maintenance.yml').read_text(encoding='utf-8')
PAGES = (ROOT / '.github/workflows/pages.yml').read_text(encoding='utf-8')
DATA = {'data/registry.source.json', 'data/catalog.json', 'data/catalog.csv', 'src/core/release-index.mjs'}


def jobs(workflow=WORKFLOW):
    """{name: (text before the steps, [step, …])}"""
    parts = re.split(r'^ {2}(?=[a-z]+:\n)', workflow.split('\njobs:\n')[1], flags=re.M)[1:]
    found = {}
    for part in parts:
        head, steps = part.split('    steps:\n')
        found[head.split(':')[0]] = head, re.split(r'^ {6}- ', steps, flags=re.M)[1:]
    return found


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.jobs = jobs()

    def step(self, job, text):
        """(position, text) of the only step that contains the text."""
        found = [(at, step) for at, step in enumerate(self.jobs[job][1]) if text in step]
        self.assertEqual(len(found), 1, (job, text))
        return found[0]

    def permissions(self, text):
        block = re.search(r'^( *)permissions:\n((?:\1 {2}\S.*\n)+)', text, re.M)
        return set(re.findall(r'\S+: \S+', block[2]))

    def test_both_jobs_run_at_their_time(self):
        self.assertEqual(list(self.jobs), ['releases', 'links'])
        times = re.findall(r"- cron: '(.*)'", WORKFLOW)
        self.assertEqual(times, ['17 21 * * *', '43 20 * * 6'])
        for name, (head, _) in self.jobs.items():
            self.assertIn(f"github.event.schedule {'==' if name == 'links' else '!='} '{times[1]}'", head)
            self.assertRegex(head, r'(?m)^    timeout-minutes: \d+$')
        self.assertRegex(WORKFLOW, r'(?m)^concurrency:\n  group: atlas-maintenance\n  cancel-in-progress: false$')

    def test_a_finding_is_not_a_failure_but_a_crash_is(self):
        for job, script, codes in [('releases', 'sync_releases.py', '03'), ('links', 'check_links.py', '034')]:
            _, step = self.step(job, script)
            self.assertRegex(step, rf'{re.escape(script)} .*\|\| code=\$\?')
            check = step.strip().splitlines()[-1].strip()
            self.assertEqual(check, '[[ ' + ' || '.join(f'$code == {code}' for code in codes) + ' ]]')

    def test_the_issue_hears_about_every_run(self):
        for job, script, option in [('releases', 'sync_releases.py', '--releases'), ('links', 'check_links.py', '--links')]:
            at, step = self.step(job, 'report_issue.py')
            self.assertGreater(at, self.step(job, script)[0])
            self.assertRegex(step, r'(?m)^ {8}if: always\(\)$')
            self.assertIn("UNFINISHED: ${{ job.status != 'success' }}", step)
            self.assertIn('if [[ "$UNFINISHED" == true ]]; then options+=(--unfinished); fi', step)
            report = re.search(r'"\$RUNNER_TEMP/\S+\.json"', self.step(job, script)[1])[0]
            self.assertIn(f'options=({option} {report} ', step)
            self.assertIn('set -euo pipefail', step)
            self.assertIn('tee -a "$GITHUB_STEP_SUMMARY"', step)
            kept = self.step(job, 'upload-artifact')[1]
            self.assertRegex(kept, r'(?m)^ {8}if: always\(\)$')
            self.assertIn(report.strip('"').replace('$RUNNER_TEMP', '${{ runner.temp }}'), kept)
            self.assertIn('retention-days: 30', kept)

    def test_an_update_that_failed_its_build_is_noticed_the_next_day(self):
        looked, step = self.step('releases', 'git ls-remote')
        self.assertIn("'atlas-refresh/*'", step)
        self.assertLess(looked, self.step('releases', 'git push')[0])
        self.assertIn('--stranded "$RUNNER_TEMP/stranded.txt"', self.step('releases', 'report_issue.py')[1])
        self.assertIn('gh api --method DELETE "$repo/git/refs/heads/$GITHUB_REF_NAME"', PAGES)

    def test_a_failed_deployment_is_looked_up_every_day(self):
        looked, step = self.step('releases', 'gh run list')
        self.assertLess(looked, self.step('releases', 'report_issue.py')[0])
        self.assertIn('--workflow pages.yml --branch main --limit 5 --json conclusion,status,url,createdAt,event', step)
        self.assertRegex(step, r'(?m)^ {8}if: always\(\)$')
        self.assertIn('--deployments "$RUNNER_TEMP/deployments.json"', self.step('releases', 'report_issue.py')[1])

    def test_a_trial_on_another_branch_leaves_the_issue_alone(self):
        _, step = self.step('releases', 'report_issue.py')
        self.assertIn("ON_MAIN: ${{ github.ref == 'refs/heads/main' }}", step)
        self.assertIn('if [[ "$ON_MAIN" != true ]]; then options+=(--dry-run); fi', step)
        self.assertRegex(self.jobs['links'][0], r"if: github\.ref == 'refs/heads/main' && \(")

    def test_each_job_may_write_only_what_it_needs(self):
        self.assertEqual(self.permissions(WORKFLOW.split('\njobs:\n')[0]), {'contents: read'})
        self.assertEqual(self.permissions(self.jobs['releases'][0]), {'contents: write', 'actions: write', 'issues: write'})
        self.assertEqual(self.permissions(self.jobs['links'][0]), {'contents: read', 'issues: write'})
        self.assertNotIn('GH_TOKEN', self.step('links', 'check_links.py')[1])
        self.assertEqual(WORKFLOW.count('persist-credentials: false'), WORKFLOW.count('actions/checkout@'))

    def test_only_the_four_data_files_are_handed_over(self):
        _, step = self.step('releases', 'git push')
        self.assertEqual([set(line.split()) for line in re.findall(r'git add -- (.*)', step)], [DATA])
        self.assertEqual(len(re.findall(r'\bgit add\b|commit -a|commit --all', WORKFLOW)), 1)
        self.assertIn("if: github.ref == 'refs/heads/main' && (github.event_name == 'schedule' || inputs.task == 'sync')", step)
        order = ['set -euo pipefail', 'jq .changed', 'release_history.py', 'git add --', 'git diff --cached --check', 'git diff --exit-code',
                 'git ls-files --others --exclude-standard', ' commit -m', 'branch="atlas-refresh/', 'git push', 'gh workflow run pages.yml --ref "$branch"']
        places = [step.index(text) for text in order]
        self.assertEqual(places, sorted(places))
        self.assertTrue(DATA <= set(re.findall(r'"([\w./-]+)"', PAGES)))

    def test_only_a_scheduled_or_requested_sync_writes(self):
        _, step = self.step('releases', 'sync_releases.py')
        self.assertIn("APPLY: ${{ github.event_name == 'schedule' || inputs.task == 'sync' }}", step)
        self.assertIn('if [[ "$APPLY" == true ]]; then options+=(--apply); fi', step)
        self.assertEqual(WORKFLOW.count('--apply'), 1)

    def test_every_action_is_pinned(self):
        actions = re.findall(r'uses: *(\S+)', WORKFLOW)
        self.assertEqual(len(actions), 4)
        self.assertEqual(len(re.findall(r'uses: \S+ # v\d+\.\d+\.\d+\n', WORKFLOW)), 4)
        for action in actions:
            self.assertRegex(action, r'^actions/[\w-]+@[0-9a-f]{40}$')


class FactsJobTests(unittest.TestCase):
    def test_the_publishers_are_asked_on_pull_requests_and_never_stop_one(self):
        head, steps = jobs(PAGES)['facts']
        for line in ("if: github.event_name == 'pull_request'", 'continue-on-error: true', 'timeout-minutes: 10', 'permissions:\n      contents: read\n'):
            self.assertIn(f'\n    {line}', head)
        self.assertNotIn(': write', head)
        checkout, ask = steps
        self.assertIn('fetch-depth: 0', checkout)
        self.assertIn('BASE: origin/${{ github.base_ref }}', ask)
        script = ask.split('run: |\n')[1]
        self.assertNotIn('${{', script)
        self.assertIn('registry.py check --facts --since "$BASE" 2>&1 || true', script)
        self.assertIn('tee -a "$GITHUB_STEP_SUMMARY"', script)
        self.assertNotRegex(PAGES, r'needs:.*\bfacts\b')


if __name__ == '__main__':
    unittest.main()
