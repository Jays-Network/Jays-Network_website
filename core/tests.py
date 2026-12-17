import json
from datetime import timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Certification, Project, ThreatEvent
from .views import build_transmission


PLAIN_STATIC = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(STORAGES=PLAIN_STATIC)
class PageTests(TestCase):
    def test_pages_render(self):
        for name in ("index", "projects", "certifications", "contact", "privacy_policy"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_seeded_content_comes_from_the_database(self):
        self.assertGreaterEqual(Project.objects.count(), 4)
        self.assertGreaterEqual(Certification.objects.count(), 4)
        self.assertContains(self.client.get(reverse("projects")), "SENTINEL_EDGE")

    def test_programming_hub_certificates(self):
        ids = {"2e1ab77c5700d65", "99d0e22fe681e9e", "25b42086434d103", "b7270d431c7f5f5",
               "51cbc3aaefcb50e", "ff4e889ad423a1c", "b381da43e1549cf", "8d9adfa4135a3e4"}
        self.assertEqual(set(Certification.objects.filter(credential_id__in=ids).values_list("credential_id", flat=True)), ids)
        self.assertEqual(Certification.objects.filter(credential_id__in=ids).count(), 8)  # C# updated, not duplicated
        self.assertContains(self.client.get(reverse("certifications")), "/certifications/view/typescript/")
        self.assertEqual(Certification.objects.count(), 8)  # placeholders removed

    def test_unpublished_items_are_hidden(self):
        Project.objects.filter(title="SENTINEL_EDGE").update(is_published=False)
        self.assertNotContains(self.client.get(reverse("projects")), "SENTINEL_EDGE")

    def test_home_page_has_no_supabase_key_or_config(self):
        with mock.patch.dict("os.environ", {"SUPABASE_URL": "https://x.supabase.co", "SUPABASE_KEY": "sekret"}):
            body = self.client.get(reverse("index")).content.decode()
        self.assertNotIn("supabase-config", body)
        self.assertNotIn("sekret", body)


@override_settings(TELEGRAM_BOT_TOKEN="t", TELEGRAM_CHAT_ID="c", STORAGES=PLAIN_STATIC)
class ContactTests(TestCase):
    payload = {"operator_id": "A*_[b]", "subject": "<b>hi</b>", "email": "a@b.co",
               "phone": "+27 1", "message": "x < y & `z` *bold* _it_"}

    def test_user_text_is_html_escaped(self):
        text = build_transmission({**self.payload, "whatsapp_avail": True, "telegram_avail": False})
        self.assertIn("&lt;b&gt;hi&lt;/b&gt;", text)
        self.assertIn("x &lt; y &amp; `z` *bold* _it_", text)
        self.assertNotIn("<b>hi</b>", text)

    @mock.patch("core.views.requests.post")
    def test_post_sends_html_parse_mode(self, post):
        r = self.client.post(reverse("contact"), self.payload)
        self.assertRedirects(r, reverse("contact"))
        self.assertEqual(post.call_args.kwargs["json"]["parse_mode"], "HTML")

    @mock.patch("core.views.requests.post", side_effect=__import__("requests").Timeout())
    def test_failure_is_reported_not_faked(self, post):
        r = self.client.post(reverse("contact"), self.payload)
        self.assertEqual(r.status_code, 502)
        self.assertContains(r, "UPLINK INTERRUPTED", status_code=502)
        self.assertContains(r, "A*_[b]", status_code=502)  # form keeps what was typed

    @mock.patch("core.views.requests.post")
    def test_honeypot_sends_nothing(self, post):
        self.client.post(reverse("contact"), {**self.payload, "website": "spam"})
        post.assert_not_called()

    @mock.patch("core.views.requests.post")
    def test_missing_required_field_rejected(self, post):
        r = self.client.post(reverse("contact"), {**self.payload, "message": ""})
        self.assertEqual(r.status_code, 400)
        post.assert_not_called()


@override_settings(STORAGES=PLAIN_STATIC)
class CertificateImageTests(TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "web").mkdir()
        (Path(self.tmp.name) / "web" / "python.jpg").write_bytes(b"\xff\xd8fakejpeg")
        self.override = override_settings(CERT_PRIVATE_DIR=Path(self.tmp.name))
        self.override.enable()
        self.url = reverse("certificate_image", args=["python"])

    def tearDown(self):
        self.override.disable()
        self.tmp.cleanup()

    def test_direct_navigation_is_refused(self):
        self.assertEqual(self.client.get(self.url, headers={"Sec-Fetch-Dest": "document", "Sec-Fetch-Site": "none"}).status_code, 403)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_hotlinking_is_refused(self):
        self.assertEqual(self.client.get(self.url, headers={"Sec-Fetch-Dest": "image", "Sec-Fetch-Site": "cross-site"}).status_code, 403)

    def test_site_image_request_gets_private_headers(self):
        r = self.client.get(self.url, headers={"Sec-Fetch-Dest": "image", "Sec-Fetch-Site": "same-origin"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("no-store", r["Cache-Control"])
        self.assertIn("noindex", r["X-Robots-Tag"])
        self.assertEqual(r["Content-Disposition"], "inline")

    def test_unknown_or_malicious_slug(self):
        h = {"Sec-Fetch-Dest": "image", "Sec-Fetch-Site": "same-origin"}
        self.assertEqual(self.client.get(reverse("certificate_image", args=["nope"]), headers=h).status_code, 404)

    def test_originals_are_not_public_static(self):
        from django.contrib.staticfiles import finders
        self.assertIsNone(finders.find("core/certs/python.jpg"))


@override_settings(STORAGES=PLAIN_STATIC)
class HomeDataDrivenTests(TestCase):
    def test_home_renders_seeded_arsenal_bars_and_lab(self):
        html = self.client.get("/").content.decode()
        for text in ("BACKEND_OPS", "Flask", "PYTHON / AUTOMATION", "90%", "NODE // ORION_CORE",
                     "HOME_ASSISTANT", "14.2 TB", "ILLUSTRATIVE FIGURES, NOT LIVE"):
            self.assertIn(text, html)

    def test_unpublished_skill_is_hidden_and_new_one_appears(self):
        from core.models import Skill, SkillCategory
        Skill.objects.filter(name="Flask").update(is_published=False)
        SkillCategory.objects.get(name="BACKEND_OPS").skills.create(name="Rust", icon="devicon-rust-plain")
        html = self.client.get("/").content.decode()
        self.assertNotIn("</i>Flask</b>", html)
        self.assertIn("</i>Rust</b>", html)


TOKEN = "t" * 32


@override_settings(THREAT_INGEST_TOKEN=TOKEN, THREAT_INGEST_RATE_LIMIT=1000, STORAGES=PLAIN_STATIC)
class ThreatFeedTests(TestCase):
    url = "/api/threats/ingest/"

    def setUp(self):
        from django.core.cache import cache
        cache.clear()

    def post(self, body, token=TOKEN, raw=False):
        headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"} if token else {}
        data = body if raw else json.dumps(body)
        return self.client.post(self.url, data=data, content_type="application/json", **headers)

    def test_mask_ip(self):
        from core.threats import mask_ip
        self.assertEqual(mask_ip("203.0.113.77"), "203.0.113.x")
        self.assertEqual(mask_ip("2001:db8:1:2::5"), "2001:0db8:0001::x")
        self.assertEqual(mask_ip("not an ip"), "unknown")

    def test_ingest_stores_masked_address_only(self):
        r = self.post({"ip": "203.0.113.77", "kind": "env_scan", "path": "/.env\n\x00", "country": "us"})
        self.assertEqual(r.status_code, 201)
        e = ThreatEvent.objects.get()
        self.assertEqual((e.ip_masked, e.kind, e.country, e.path), ("203.0.113.x", "ENV_SCAN", "US", "/.env"))
        public = self.client.get("/api/threats/recent/")
        self.assertNotIn("203.0.113.77", public.content.decode())
        self.assertEqual(public.json()["blocked_24h"], 1)
        self.assertIn("max-age=5", public["Cache-Control"])

    def test_auth_required_and_disabled_without_token(self):
        self.assertEqual(self.post({"kind": "X1"}, token="wrong").status_code, 401)
        self.assertEqual(self.post({"kind": "X1"}, token=None).status_code, 401)
        self.assertEqual(ThreatEvent.objects.count(), 0)
        with override_settings(THREAT_INGEST_TOKEN=""):
            self.assertEqual(self.post({"kind": "X1"}).status_code, 503)

    def test_validation_and_limits(self):
        self.assertEqual(self.post({"kind": "bad kind!"}).status_code, 400)
        self.assertEqual(self.post({"action": "NUKE"}).status_code, 400)
        self.assertEqual(self.post("{not json", raw=True).status_code, 400)
        self.assertEqual(self.post({"events": []}).status_code, 400)
        self.assertEqual(self.post({"events": [{}] * 51}).status_code, 400)
        self.assertEqual(self.post({"path": "x" * 40000}).status_code, 413)
        self.assertEqual(ThreatEvent.objects.count(), 0)

    def test_batch_and_future_time_clamped(self):
        r = self.post({"events": [{"time": "2999-01-01T00:00:00Z", "kind": "PHP_PROBE"}, {}]})
        self.assertEqual(r.status_code, 201)
        self.assertLessEqual(max(ThreatEvent.objects.values_list("created_at", flat=True)), timezone.now())

    @override_settings(THREAT_INGEST_RATE_LIMIT=2)
    def test_rate_limit(self):
        codes = [self.post({"kind": "X1"}).status_code for _ in range(4)]
        self.assertEqual(codes, [201, 201, 429, 429])

    @override_settings(THREAT_RETENTION_DAYS=30, THREAT_MAX_ROWS=3)
    def test_prune_by_age_and_cap(self):
        from core.threats import prune
        now = timezone.now()
        ThreatEvent.objects.create(created_at=now - timedelta(days=31))
        for i in range(5):
            ThreatEvent.objects.create(created_at=now - timedelta(minutes=i))
        self.assertEqual(prune(now), 3)
        self.assertEqual(ThreatEvent.objects.count(), 3)
