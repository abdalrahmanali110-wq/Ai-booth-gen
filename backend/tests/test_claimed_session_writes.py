"""Claimed sessions must remain writable for the verified claimant on a new device."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Avoid importing database client during module load.
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-service-key")
os.environ.setdefault("SUPABASE_ANON_KEY", "test-anon-key")

from app.core.config import DEFAULT_USER_ID  # noqa: E402
from app.services.auth_service import (  # noqa: E402
    session_belongs_to_visitor,
    session_writable_by,
)


class ClaimedSessionWriteTests(unittest.TestCase):
    def test_visitor_match_still_allows_writes(self):
        session = {
            "visitor_id": "visitor-a",
            "claimed_user_id": "user-a",
            "user_id": "user-a",
        }
        self.assertTrue(
            session_writable_by(session, visitor_id="visitor-a", auth_user_id=None)
        )

    def test_mismatched_visitor_without_auth_denied(self):
        session = {
            "visitor_id": "visitor-a",
            "claimed_user_id": "user-a",
            "user_id": "user-a",
        }
        self.assertFalse(
            session_writable_by(session, visitor_id="visitor-b", auth_user_id=None)
        )

    def test_claimed_user_on_new_visitor_can_write(self):
        """Cross-device: history lists via claimed_user_id, writes must also work."""
        session = {
            "visitor_id": "visitor-original",
            "claimed_user_id": "user-a",
            "user_id": "user-a",
        }
        self.assertTrue(
            session_writable_by(
                session, visitor_id="visitor-new-device", auth_user_id="user-a"
            )
        )

    def test_other_claimed_user_cannot_write(self):
        session = {
            "visitor_id": "visitor-a",
            "claimed_user_id": "user-a",
            "user_id": "user-a",
        }
        self.assertFalse(
            session_writable_by(
                session, visitor_id="visitor-b", auth_user_id="user-attacker"
            )
        )

    def test_default_user_id_alone_does_not_grant_writes(self):
        session = {
            "visitor_id": "visitor-a",
            "claimed_user_id": None,
            "user_id": DEFAULT_USER_ID,
        }
        self.assertFalse(
            session_writable_by(
                session, visitor_id="visitor-b", auth_user_id=DEFAULT_USER_ID
            )
        )

    def test_session_belongs_to_visitor_helpers(self):
        session = {"visitor_id": "v1"}
        self.assertTrue(session_belongs_to_visitor(session, "v1"))
        self.assertFalse(session_belongs_to_visitor(session, "v2"))


if __name__ == "__main__":
    unittest.main()
