import base64
import hashlib
import unittest
from unittest.mock import patch, Mock
from github_actions_service import RunStatus
import public_revisions as p


class Public(unittest.TestCase):
    def request(self,repo,path):
        if path.startswith('git/ref/'):
            return dict(ref='refs/heads/master',object=dict(type='commit',sha='a'*40))
        name=path.partition('?')[0].split('/')[-1]
        data={'globals.h':b'#define CS_VERSION "2.26.12-12108"\n',
              'oscam-emu.patch':b'patch version: 2.26.12-12100-802 (90a6f65a)\ndiff --git a/x b/x\n',
              'oscam-emu-803.patch':b'patch version: 2.26.12-12102-803\ndiff --git a/y b/y\n'}[name]
        return dict(path=name,type='file',encoding='base64',content=base64.b64encode(data).decode(),
                    sha=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest())

    def test_languages_and_revisions(self):
        failure=RunStatus(1,'completed','failure','https://github.com/x')
        with patch.object(p,'read',side_effect=self.request),patch.object(p.PublicGitHubActionsService,'latest_run',return_value=failure):
            self.assertEqual(len(p.TEXT),8)
            for lang,labels in p.TEXT.items():
                text,url=p.report(lang,p.PublicGitHubActionsService('speedy005/oscam-emu-new'))
                for part in ('r12108','r12100','r12102',labels.split('|')[2]):
                    self.assertIn(part,text)
                self.assertNotIn(labels.split('|')[1],text)
                self.assertEqual(url,failure.url)

    def test_review_only_with_evidence(self):
        run=RunStatus(2,'waiting',None,'')
        with patch.object(p,'read',return_value=[]) as read:
            self.assertEqual(p.state(run,'oscam-emu-new'),3)
            read.return_value=[{'reviewers':[{'type':'Team','reviewer':{'id':7}}]}]
            self.assertEqual(p.state(run,'oscam-emu-new'),1)
            self.assertEqual(p.state(RunStatus(2,'completed','failure',''),'oscam-emu-new'),2)
            self.assertEqual(p.state(RunStatus(2,'completed','action_required',''),'oscam-emu-new'),8)

    def test_wrong_variant_or_hash(self):
        with patch.object(p,'read',side_effect=self.request):
            with self.assertRaises(ValueError):p.published('oscam-emu.patch',803,'a'*40)
        row=self.request(p.PATCH,'contents/oscam-emu.patch')
        row['sha']='0'*40
        with patch.object(p,'read',return_value=row):
            with self.assertRaises(ValueError):p.published('oscam-emu.patch',802,'a'*40)

    def test_anonymous(self):
        with patch.object(p,'build_opener') as opener:
            reply=opener.return_value.open.return_value.__enter__.return_value
            reply.read.return_value=b'{}'
            reply.getcode.return_value=200
            p.read(p.MIRROR,'git/ref/heads/master')
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(req.get_method(),'GET')
            self.assertIsNone(req.get_header('Authorization'))
            with self.assertRaises(ValueError):p.read(p.MIRROR,'../../user')
            self.assertEqual(opener.return_value.open.call_count,1)
