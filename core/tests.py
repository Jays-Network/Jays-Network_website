from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Certification, Project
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

    def test_supabase_config_is_json_not_inline_js(self):
        with mock.patch.dict("os.environ", {"SUPABASE_URL": "https://x.supabase.co", "SUPABASE_KEY": 'k"</script>'}):
            body = self.client.get(reverse("index")).content.decode()
        self.assertIn('id="supabase-config"', body)
        self.assertNotIn('k"</script>', body)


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
        for text in ("BACKEND_OPS", "Kotlin", "PYTHON / AUTOMATION", "90%", "NODE // PROXMOX_MAC",
                     "HOME_ASSISTANT", "14.2 TB", "ILLUSTRATIVE FIGURES, NOT LIVE"):
            self.assertIn(text, html)

    def test_unpublished_skill_is_hidden_and_new_one_appears(self):
        from core.models import Skill, SkillCategory
        Skill.objects.filter(name="Kotlin").update(is_published=False)
        SkillCategory.objects.get(name="BACKEND_OPS").skills.create(name="Django", icon="devicon-django-plain")
        html = self.client.get("/").content.decode()
        self.assertNotIn("</i>Kotlin</b>", html)
        self.assertIn("</i>Django</b>", html)
