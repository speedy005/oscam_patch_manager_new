"""Offline checks for the existing sync button. No real vault, processes or GitHub."""
import base64
import os
import unittest
from threading import Event
from unittest.mock import patch, Mock

os.environ['QT_QPA_PLATFORM']='offscreen'
import oscam_git_sync as sync
import oscam_revision as revision
real_api = sync._api


class Production(unittest.TestCase):
    def setUp(self):
        self.token='github_pat_fixture'
        self.sha='a'*40
        self.repo=dict(full_name='speedy005/oscam-sync',owner=dict(id=67871007),
                       default_branch='master',permissions=dict(push=True))
        self.user=dict(login='speedy005',id=67871007)
        self.run=dict(id=91,workflow_id=42,repository=self.repo,path=sync.WORKFLOW,
                      event='workflow_dispatch',head_branch='master',actor=self.user,
                      status='completed',conclusion='success')
        self.sent=[]
        self.logs=[]
        self.api=patch.object(sync,'_api',side_effect=self.request)
        self.api.start()
        self.addCleanup(self.api.stop)
        self.mirror=patch.object(sync,'verify_synced_revision',return_value=(self.sha,'12100'))
        self.verify=self.mirror.start()
        self.addCleanup(self.mirror.stop)

    def request(self,token,method,path,*,params=None,payload=None):
        if method=='POST':
            self.sent.append((path,payload))
            self.assertEqual(token,self.token)
            return dict(workflow_run_id=91)
        self.assertEqual(method,'GET')
        if path=='/user':return self.user
        if path==sync.REPOSITORY:return self.repo
        if path==sync.REPOSITORY+'/actions/workflows/sync-oscam.yml':
            return dict(id=42,state='active',path=sync.WORKFLOW)
        if path==sync.REPOSITORY+'/actions/runs/91':return self.run
        self.assertIsNone(token)
        if path.endswith('/contents/'+sync.WORKFLOW):
            self.assertEqual(params,{'ref':'master'})
            return dict(encoding='base64',content=base64.b64encode(b'on:\n  workflow_dispatch:\n'))
        if '/git/ref/heads/' in path:return {'object':dict(sha=self.sha)}
        if path.endswith('/pulls'):return []
        if '/contents/' in path:return dict(sha=self.sha)
        if path.endswith('/runs'):
            repo=path.split('/')[3]
            filename=path.split('/')[-2]
            if filename=='phase6-observe.yml':
                self.assertEqual(params['event'],'pull_request')
                self.assertEqual(params['branch'],'oscam-gitlab')
            return dict(workflow_runs=[dict(id=2,path='.github/workflows/'+filename,
                repository=dict(full_name='speedy005/'+repo),head_branch=params['branch'],
                status='completed',conclusion='skipped',head_sha=self.sha)])
        self.fail(path)

    def start(self):
        return sync.dispatch_and_verify(self.token,lambda *row:self.logs.append(row),Event())

    def test_only_mirror_is_dispatched(self):
        self.assertEqual(self.start(),(self.sha,'12100'))
        self.assertEqual(self.sent,[('/repos/speedy005/oscam-sync/actions/workflows/42/dispatches',{'ref':'master'})])
        text=str(self.logs)
        for part in ('oscam-emu.patch','oscam-emu-803.patch','sync-gitlab.yml','chain-health.yml',
                     'phase6-observe.yml','skipped','create-patch.yml','oscam-gitlab'):
            self.assertIn(part,text)
        self.assertNotIn(self.token,text)

    def test_wrong_owner_and_no_write(self):
        for obj,key,value in [(self.user,'login','other'),(self.user,'id',1),
                              (self.repo['permissions'],'push',False),(self.repo,'default_branch','other')]:
            with patch.dict(obj,{key:value}),self.assertRaises(sync.SyncError):
                self.start()
        self.assertFalse(self.sent)

    def test_wrong_run_does_not_confirm(self):
        self.run['path']='.github/workflows/chain-health.yml'
        with self.assertRaises(sync.SyncError):self.start()
        self.verify.assert_not_called()
        self.assertFalse(self.logs[1:])

    def test_public_failure_is_unknown(self):
        with patch.object(sync,'_api',side_effect=sync.SyncError('http',403)):
            sync.chain_status(self.sha,lambda k,v:self.logs.append(v),Event())
        self.assertEqual(len(self.logs),13)
        self.assertTrue(all(x.endswith('?') for x in self.logs))

    def test_sync_git_targets(self):
        run=Mock(return_value=self.sha+'\tHEAD\n'+self.sha+'\trefs/heads/master\n')
        revision._heads(run,True,sync=True)
        self.assertEqual([x.args[2] for x in run.call_args_list],
            ['https://git.streamboard.info/common/oscam.git','https://github.com/speedy005/oscam-git.git'])

    def test_revocation_hides_button(self):
        from PyQt6.QtWidgets import QApplication,QWidget,QPushButton
        app=QApplication.instance() or QApplication([])
        owner=QWidget()
        owner.LANG='de'
        button=QPushButton(owner)
        with patch.object(sync.SyncController,'developer_enabled',return_value=False):
            ctrl=sync.SyncController(owner,button)
            self.addCleanup(lambda: app.processEvents())
            self.addCleanup(ctrl.close)
            with patch.object(ctrl,'developer_enabled',return_value=True),patch.object(ctrl,'start') as start:
                ctrl.verified=True
                ctrl.update_visibility()
                self.assertFalse(button.isHidden())
                ctrl.revalidate()
                self.assertTrue(button.isHidden())
                start.assert_called_once_with('refresh')
        owner.close()

    def test_api_transport(self):
        with patch.object(sync.requests,'request') as request:
            response=request.return_value.__enter__.return_value
            response.status_code=200
            response.json.return_value={'workflow_run_id':42}
            reply=self.transport(self.token)
            self.assertEqual(reply['workflow_run_id'],42)
            kwargs=request.call_args.kwargs
            self.assertEqual(kwargs['headers']['Authorization'],'Bearer '+self.token)
            self.assertFalse(kwargs['allow_redirects'])
            self.assertTrue(callable(kwargs['auth']))
            self.transport(None)
            self.assertNotIn('Authorization',request.call_args.kwargs['headers'])

    def transport(self, token):
        if token:
            return real_api(token,'POST',sync.REPOSITORY+'/actions/workflows/42/dispatches',
                            payload={'ref':'master'})
        return real_api(None,'GET',sync.REPOSITORY+'/actions/workflows/chain-health.yml/runs')
