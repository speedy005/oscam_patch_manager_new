"""Simulate Paramiko's pre-authentication callback without sockets or real passwords."""
import unittest
from unittest.mock import patch, Mock
import paramiko
import receiver_host_keys as keys
import webif_style_transfer as transfer
import cam_access as cam


class ImageReview(unittest.TestCase):
    def setUp(self):
        self.items={}
        self.events=[]
        self.names=('Box · A','Box · B')
        self.answer=True
        vault=Mock(get=self.items.get,put=self.items.__setitem__)
        store=patch.object(transfer,'Vault',return_value=vault)
        store.start()
        self.addCleanup(store.stop)
        token=keys.image_review.set((self.names,self.review))
        self.addCleanup(keys.image_review.reset,token)

    def review(self,details):
        self.events.append(('review',details[-2],details[-1]))
        return self.answer

    def login(self,index,raw,fail=False):
        key=Mock()
        key.asbytes.return_value=raw
        def connect(client,host,**kwargs):
            client._policy.missing_host_key(client,host,key)
            self.events.append('auth')
            if fail:
                raise paramiko.AuthenticationException()
            client._transport=Mock()
        p=cam.SSHLogin(self.names[index],'192.168.1.10',22,'test')
        with patch.object(paramiko.SSHClient,'connect',connect):
            with cam.ssh_session(p,'dummy'):
                pass

    def test_return_and_change(self):
        self.login(0,b'a')
        self.login(1,b'b')
        self.login(0,b'a')
        self.assertEqual(self.events,[('review',[],False),'auth']*2+['auth'])
        before=self.items.copy()
        with self.assertRaises(keys.ImageReviewCancelled):
            self.login(0,b'b')
        self.assertEqual(self.events[-1],('review',[self.names[1]],True))
        self.answer=False
        with self.assertRaises(keys.ImageReviewCancelled):
            self.login(0,b'changed')
        self.assertEqual(before,self.items)
        self.answer=True
        self.login(0,b'changed')
        self.assertNotEqual(before,self.items)

    def test_cancel_shared_and_wrong_password(self):
        self.answer=False
        with self.assertRaises(keys.ImageReviewCancelled):
            self.login(0,b'a')
        self.assertFalse(self.items)
        self.answer=True
        with self.assertRaisesRegex(cam.CamError,'auth_failed'):
            self.login(0,b'a',True)
        self.events.clear()
        self.login(0,b'a')
        self.login(1,b'a')
        self.assertEqual(self.events,['auth',('review',[self.names[0]],False),'auth'])
