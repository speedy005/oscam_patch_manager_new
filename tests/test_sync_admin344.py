"""Offline GitHub and console boundaries. No network, credentials or user files."""
import base64
from pathlib import Path
import tempfile
from threading import Event
import unittest
from unittest.mock import Mock, patch
import oscam_git_sync as sync
import sync_admin as admin


class Admin(unittest.TestCase):
    def setUp(self):
        self.token="github_pat_fixture"
        self.sent=[]
        self.logs=[]
        self.stop=Event()
        self.owner=sync.ACCOUNT_ID
        self.busy=False
        self.failure=False
        self.source=b"on:\n  workflow_dispatch:\n"
        root=self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch("paths.CONFIG_FILE",str(Path(root)/"config")))
        self.enterContext(patch.object(sync,"_api",side_effect=self.api))
        self.enterContext(patch.object(sync,"verify_synced_revision",return_value=("a"*40,"12108")))
        self.enterContext(patch.object(admin,"revisions"))

    def api(self,token,method,path,**kwargs):
        if path=="/user":
            return dict(login="speedy005",id=self.owner)
        name="/".join(path.split("/")[2:4])
        owner=dict(id=sync.ACCOUNT_ID)
        if path.endswith(name):
            return dict(full_name=name,owner=owner,permissions=dict(push=True),default_branch="master")
        if "/contents/" in path:
            return dict(encoding="base64",content=base64.b64encode(self.source))
        if path.endswith(".yml"):
            return dict(id=14,path=".github/workflows/"+path.split("/")[-1],state="active")
        if path.endswith("/actions/runs"):
            return dict(workflow_runs=[dict(id=77)])
        if path.endswith("/runs"):
            return dict(total_count=int(self.busy),workflow_runs=[])
        if method=="POST":
            self.assertEqual(kwargs["payload"],{"ref":"master"})
            self.sent.append(name)
            return dict(workflow_run_id=77)
        if path.endswith("/jobs"):
            return dict(total_count=1,jobs=[dict(id=22,run_id=77,name="Compile",status="completed",conclusion="success",
                steps=[dict(name=self.token,number=1,status="completed",conclusion="success")])])
        if path.endswith("/77"):
            file="sync-gitlab.yml"
            if name.endswith("oscam-sync"):
                file="sync-oscam.yml" if len(self.sent)==1 else "chain-health.yml"
            return dict(id=77,workflow_id=14,path=".github/workflows/"+file,event="workflow_dispatch",actor=owner,
                        head_branch="master",head_sha="b"*40,repository=dict(full_name=name),status="completed",
                        conclusion="failure" if self.failure else "success")
        if "/git/ref/" in path:
            return {"object":dict(sha="a"*40)}
        self.fail(path)

    def start_plan(self,plan):
        self.enterContext(patch.object(admin,"job_log"))
        return admin.execute(self.token,plan,lambda *row:self.logs.append(row),
                             lambda:not self.stop.is_set(),self.stop,"de")

    def test_sequence_and_steps(self):
        self.assertEqual(self.start_plan(admin.ORDER),("a"*40,"12108"))
        self.assertEqual(self.sent,["speedy005/"+v[0] for v in admin.TARGETS.values()])
        self.assertIn("Compile",str(self.logs))
        self.assertNotIn(self.token,str(self.logs))
        self.assertIn("r12108",str(self.logs))
        self.assertIn("actions/runs/77",str(self.logs))

    def test_independent_emu(self):
        self.start_plan(("803",))
        self.assertEqual(self.sent,["speedy005/oscam-emu-803"])

    def test_individual_repositories(self):
        from oscam_revision import RevisionResult
        result=RevisionResult("local",remote="a"*40,remote_rev="12108",heads=("a"*40,)*2)
        with patch("oscam_revision.inspect_revision",return_value=result),patch("paths.find_git_executable",return_value="git"):
            for repo in admin.REPOS:
                self.start_plan(("inspect",repo))
                if repo=="oscam-sync":
                    self.assertIn("speedy005/oscam-git · r12108",str(self.logs))
                self.start_plan(("observe",repo))
                self.assertIn(admin.run_url(repo,77),str(self.logs))
        self.assertFalse(self.sent)
        for plan in (("observe","elsewhere"),("inspect","../other"),("release","oscam-emu-patch")):
            with self.assertRaises(sync.SyncError):
                self.start_plan(plan)

    def test_no_dispatch(self):
        for plan in (("802","802"),("publish",),("merge",)):
            with self.assertRaises(sync.SyncError):
                self.start_plan(plan)
        self.busy=True
        with self.assertRaisesRegex(sync.SyncError,"busy"):
            self.start_plan(admin.ORDER)
        self.busy=False
        self.owner=123
        with self.assertRaisesRegex(sync.SyncError,"identity"):
            self.start_plan(admin.ORDER)
        self.owner=sync.ACCOUNT_ID
        self.source+=b"jobs:\n  run: gh release create test\n"
        with self.assertRaisesRegex(sync.SyncError,"workflow"):
            self.start_plan(admin.ORDER)
        self.assertFalse(self.sent)

    def test_stop_after_failure(self):
        self.failure=True
        with self.assertRaisesRegex(sync.SyncError,"failed"):
            self.start_plan(admin.ORDER)
        self.assertEqual(len(self.sent),1)

    def test_links_and_credentials(self):
        self.assertTrue(admin.safe_link(admin.run_url("oscam-emu-803",77)))
        for suffix in ("?token=foo","/../settings","@example.org"):
            self.assertFalse(admin.safe_link(admin.run_url("oscam-sync",77)+suffix))
        for value in ("Authorization: Bearer abc","password=abc","https://example.test/a?sig=abc"):
            self.assertNotIn("abc",admin.safe_output(value,self.token))
        self.assertEqual(len(admin.WORDS),8)

    def test_job_redirect(self):
        with patch.object(admin.requests,"get") as get:
            reply=get.return_value.__enter__.return_value
            reply.status_code=302
            reply.headers={"Location":"https://evil.example.com/?abc"}
            with self.assertRaises(sync.SyncError):
                admin.job_log(self.token,"/fake",Mock(),lambda:True)
            get.assert_called_once()
            first,second=Mock(),Mock()
            first.__enter__=Mock(return_value=first)
            second.__enter__=Mock(return_value=second)
            first.__exit__=second.__exit__=Mock(return_value=False)
            first.status_code=302
            first.headers={"Location":"https://logs.blob.core.windows.net/test?sig=secret"}
            second.status_code=200
            second.iter_content.return_value=[b"start\ngithub_pat_",b"fixture\npassword=abc\nend"]
            get.side_effect=[first,second]
            admin.job_log(self.token,"/fake",lambda *row:self.logs.append(row),lambda:True)
            self.assertNotIn("headers",get.call_args.kwargs)
            self.assertIn("start",str(self.logs))
            self.assertIn("end",str(self.logs))
            self.assertNotIn("abc",str(self.logs))
            self.assertNotIn(self.token,str(self.logs))

    def test_stop_and_lock(self):
        from paths import CONFIG_FILE
        from PyQt6.QtCore import QLockFile
        lock=QLockFile(CONFIG_FILE+".oscam-sync.lock")
        self.assertTrue(lock.tryLock())
        try:
            with self.assertRaisesRegex(sync.SyncError,"busy"):
                self.start_plan(admin.ORDER)
        finally:
            lock.unlock()
        self.stop.set()
        self.start_plan(admin.ORDER)
        self.assertFalse(self.sent)
