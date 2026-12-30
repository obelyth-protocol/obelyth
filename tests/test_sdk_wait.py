"""Polling behavior for fine-tuning jobs, without a running node."""

import unittest
from unittest.mock import Mock, patch

from sdk.obelyth import FineTuneJob, ObelythClient


class TestFineTuneJobWait(unittest.TestCase):
    def test_wait_returns_terminal_poll_without_sleeping_again(self):
        for status in ('done', 'failed', 'faulted', 'disputed'):
            with self.subTest(status=status):
                job = FineTuneJob('job-1', 'pending', 'model')
                assigned = FineTuneJob(job.job_id, 'assigned', job.model_id)
                final = FineTuneJob(job.job_id, status, job.model_id)
                client = Mock(spec=ObelythClient)
                client.get_job.side_effect = [assigned, final]

                with patch('sdk.obelyth.time.sleep') as sleep:
                    self.assertIs(job.wait(client), final)

                sleep.assert_called_once_with(5)
                self.assertEqual(client.get_job.call_count, 2)
                client.get_job.assert_called_with(job.job_id)
