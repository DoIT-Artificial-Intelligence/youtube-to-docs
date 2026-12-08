import os
import unittest
from unittest.mock import patch

import requests

from youtube_to_docs import main
from youtube_to_docs.cohere_transcribe import (
    COHERE_CHUNK_SECONDS,
    COHERE_TRANSCRIBE_HF_ID,
    CohereSetupError,
    CohereTranscribeProvider,
    best_cohere_precision,
    check_cohere_hardware,
    check_cohere_server,
    transcribe_cohere,
)
from youtube_to_docs.llms import get_model_pricing
from youtube_to_docs.nemotron_transcribe import GpuInfo
from youtube_to_docs.providers import get_provider
from youtube_to_docs.translate import parse_corrected_captions_arg

A100_40 = GpuInfo("NVIDIA A100-SXM4-40GB", 40960, 8.0)
L4 = GpuInfo("NVIDIA L4", 23034, 8.9)
RTX_3060 = GpuInfo("NVIDIA GeForce RTX 3060", 12288, 8.6)
SMALL_GPU = GpuInfo("NVIDIA GeForce RTX 3050", 8192, 8.6)
T4 = GpuInfo("Tesla T4", 15360, 7.5)


class TestBestPrecision(unittest.TestCase):
    def test_supported_gpus(self):
        self.assertEqual(best_cohere_precision(A100_40), "BF16")
        self.assertEqual(best_cohere_precision(L4), "BF16")
        self.assertEqual(best_cohere_precision(RTX_3060), "BF16")

    def test_too_small_or_too_old(self):
        self.assertIsNone(best_cohere_precision(SMALL_GPU))
        self.assertIsNone(best_cohere_precision(T4))


class TestCheckHardware(unittest.TestCase):
    def test_ok(self):
        ok, message = check_cohere_hardware([L4], platform="linux")
        self.assertTrue(ok)
        self.assertIn("NVIDIA L4", message)
        self.assertIn("BF16", message)

    def test_picks_largest_gpu(self):
        ok, message = check_cohere_hardware([RTX_3060, A100_40], platform="linux")
        self.assertTrue(ok)
        self.assertIn("A100", message)

    def test_too_small(self):
        ok, message = check_cohere_hardware([SMALL_GPU], platform="linux")
        self.assertFalse(ok)
        self.assertIn("too small", message)

    def test_no_driver(self):
        with patch("youtube_to_docs.cohere_transcribe.detect_gpus", return_value=None):
            ok, message = check_cohere_hardware(platform="linux")
        self.assertFalse(ok)
        self.assertIn("nvidia-smi", message)

    def test_no_gpus(self):
        ok, message = check_cohere_hardware([], platform="linux")
        self.assertFalse(ok)
        self.assertIn("found no GPUs", message)

    def test_needs_linux(self):
        ok, message = check_cohere_hardware([L4], platform="win32")
        self.assertFalse(ok)
        self.assertIn("Linux", message)


class TestMainHardwareCheck(unittest.TestCase):
    args = ["dQw4w9WgXcQ", "-t", "cohere-transcribe-2.0", "-o", "none"]

    @patch("youtube_to_docs.main.get_youtube_service")
    @patch("youtube_to_docs.main.check_cohere_server")
    @patch(
        "youtube_to_docs.main.check_cohere_hardware",
        return_value=(False, "nvidia-smi found no GPUs."),
    )
    def test_stops_before_any_work(self, _, mock_server, mock_youtube):
        with (
            patch.dict(os.environ, {}, clear=False),
            self.assertRaisesRegex(CohereSetupError, "found no GPUs"),
        ):
            os.environ.pop("COHERE_TRANSCRIBE_URL", None)
            main.main(self.args)
        mock_server.assert_not_called()
        mock_youtube.assert_not_called()

    @patch("youtube_to_docs.main.get_youtube_service")
    @patch(
        "youtube_to_docs.main.check_cohere_server",
        return_value=(False, "No Cohere Transcribe server at http://127.0.0.1:8000/v1"),
    )
    @patch(
        "youtube_to_docs.main.check_cohere_hardware",
        return_value=(True, "NVIDIA L4 can run it in BF16."),
    )
    def test_needs_a_server(self, _, __, mock_youtube):
        with (
            patch.dict(os.environ, {}, clear=False),
            self.assertRaisesRegex(CohereSetupError, "No Cohere Transcribe server"),
        ):
            os.environ.pop("COHERE_TRANSCRIBE_URL", None)
            main.main(self.args)
        mock_youtube.assert_not_called()

    @patch("youtube_to_docs.main.get_youtube_service")
    @patch(
        "youtube_to_docs.main.check_cohere_server",
        return_value=(False, "No Cohere Transcribe server at http://gpu-box:8000/v1"),
    )
    @patch("youtube_to_docs.main.check_cohere_hardware")
    def test_remote_server_skips_hardware_check(self, mock_hardware, _, __):
        with (
            patch.dict(os.environ, {"COHERE_TRANSCRIBE_URL": "http://gpu-box:8000/v1"}),
            self.assertRaises(CohereSetupError),
        ):
            main.main(self.args)
        mock_hardware.assert_not_called()

    @patch(
        "youtube_to_docs.main.check_cohere_hardware",
        return_value=(False, "nvidia-smi found no GPUs."),
    )
    def test_cli_exits_cleanly(self, _):
        with (
            patch.dict(os.environ, {}, clear=False),
            patch("sys.argv", ["youtube-to-docs", *self.args]),
            self.assertRaises(SystemExit) as cm,
        ):
            os.environ.pop("COHERE_TRANSCRIBE_URL", None)
            main.main()
        self.assertEqual(cm.exception.code, 1)


class TestServer(unittest.TestCase):
    @patch("youtube_to_docs.cohere_transcribe.requests.get")
    def test_server_ok_hf_id(self, mock_get):
        mock_get.return_value.json.return_value = {
            "data": [{"id": COHERE_TRANSCRIBE_HF_ID}]
        }
        with patch.dict(os.environ, {"COHERE_TRANSCRIBE_URL": "http://box:8000/v1/"}):
            ok, _ = check_cohere_server()
        self.assertTrue(ok)
        mock_get.assert_called_once_with("http://box:8000/v1/models", timeout=10)

    @patch("youtube_to_docs.cohere_transcribe.requests.get")
    def test_server_ok_cohere_alias(self, mock_get):
        mock_get.return_value.json.return_value = {"data": [{"id": "cohere"}]}
        ok, _ = check_cohere_server()
        self.assertTrue(ok)

    @patch("youtube_to_docs.cohere_transcribe.requests.get")
    def test_server_serves_another_model(self, mock_get):
        mock_get.return_value.json.return_value = {"data": [{"id": "other"}]}
        ok, message = check_cohere_server()
        self.assertFalse(ok)
        self.assertIn("serves other", message)

    @patch(
        "youtube_to_docs.cohere_transcribe.requests.get",
        side_effect=requests.ConnectionError("refused"),
    )
    def test_server_down(self, _):
        ok, message = check_cohere_server()
        self.assertFalse(ok)
        self.assertIn("refused", message)


def _response(text, words, duration=10.0):
    return {
        "duration": duration,
        "language": "en",
        "text": text,
        "segments": [],
        "words": [{"word": w, "start": s, "end": e} for w, s, e in words],
    }


class TestTranscribe(unittest.TestCase):
    def setUp(self):
        def fake_ffmpeg(cmd, check):
            with open(cmd[-1], "wb") as f:
                f.write(b"flac-bytes")

        patcher = patch(
            "youtube_to_docs.cohere_transcribe.subprocess.run",
            side_effect=fake_ffmpeg,
        )
        self.mock_run = patcher.start()
        self.addCleanup(patcher.stop)

    @patch(
        "youtube_to_docs.cohere_transcribe._resolve_served_model",
        return_value=COHERE_TRANSCRIBE_HF_ID,
    )
    @patch("youtube_to_docs.cohere_transcribe._transcribe_chunk")
    def test_word_timestamps_become_srt(self, mock_chunk, _):
        mock_chunk.return_value = _response(
            "Good morning.",
            [("Good", 1.0, 1.4), ("morning.", 1.5, 2.0)],
        )
        text, srt, in_tok, out_tok = transcribe_cohere("a.m4a", "url", "en", 30)

        self.assertEqual(text, "Good morning.")
        self.assertEqual(
            srt,
            "1\n00:00:01,000 --> 00:00:02,000\nGood morning.\n",
        )
        self.assertEqual((in_tok, out_tok), (0, 0))
        self.assertNotIn("-ss", self.mock_run.call_args.args[0])

    @patch(
        "youtube_to_docs.cohere_transcribe._resolve_served_model",
        return_value=COHERE_TRANSCRIBE_HF_ID,
    )
    @patch("youtube_to_docs.cohere_transcribe._transcribe_chunk")
    def test_long_audio_is_chunked(self, mock_chunk, _):
        mock_chunk.side_effect = [
            _response("One.", [("One.", 1.0, 1.5)], COHERE_CHUNK_SECONDS),
            _response("Two.", [("Two.", 2.0, 2.5)], 60.0),
        ]
        text, srt, _, _ = transcribe_cohere(
            "a.m4a", "url", "en", COHERE_CHUNK_SECONDS + 60
        )

        self.assertEqual(text, "One. Two.")
        self.assertIn("01:00:02,000 --> 01:00:02,500\nTwo.", srt)
        second_cmd = self.mock_run.call_args_list[1].args[0]
        self.assertEqual(second_cmd[second_cmd.index("-ss") + 1], "3600")

    @patch(
        "youtube_to_docs.cohere_transcribe._resolve_served_model",
        return_value="cohere",
    )
    @patch("youtube_to_docs.cohere_transcribe.requests.post")
    def test_request_payload(self, mock_post, _):
        mock_post.return_value.json.return_value = _response("Hi.", [("Hi.", 0.1, 0.3)])
        with patch.dict(os.environ, {"COHERE_TRANSCRIBE_URL": "http://box:8000/v1"}):
            transcribe_cohere("a.m4a", "url", "en-US", 10)

        self.assertEqual(
            mock_post.call_args.args[0], "http://box:8000/v1/audio/transcriptions"
        )
        self.assertEqual(
            mock_post.call_args.kwargs["data"],
            {
                "model": "cohere",
                "response_format": "verbose_json",
                "timestamp_granularities[]": "word",
                "language": "en",
            },
        )
        self.assertEqual(mock_post.call_args.kwargs["files"]["file"][2], "audio/flac")

    @patch(
        "youtube_to_docs.cohere_transcribe._resolve_served_model",
        return_value=COHERE_TRANSCRIBE_HF_ID,
    )
    @patch(
        "youtube_to_docs.cohere_transcribe._transcribe_chunk",
        side_effect=requests.ConnectionError("refused"),
    )
    def test_server_error(self, _, __):
        text, srt, _, _ = transcribe_cohere("a.m4a", "url", "en", 10)
        self.assertEqual(text, "Error: Cohere Transcribe server failed: refused")
        self.assertEqual(srt, "")

    def test_provider_routing(self):
        provider = get_provider("cohere-transcribe-2.0")
        self.assertIsInstance(provider, CohereTranscribeProvider)

    def test_pricing(self):
        self.assertEqual(get_model_pricing("cohere-transcribe-2.0"), (0, 0))

    def test_corrected_captions_source(self):
        self.assertEqual(
            parse_corrected_captions_arg("gemini-4-carbon-cohere-transcribe-2.0"),
            ("gemini-4-carbon", "cohere-transcribe-2.0"),
        )


if __name__ == "__main__":
    unittest.main()
