"""An alias or title must never redirect an ID to another notebook."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from notebooklm_tools.core.alias import AliasManager
from notebooklm_tools.services import chats, smart_select
from notebooklm_tools.services.errors import NotFoundError

REAL_ID = "11111111-2222-3333-4444-555555555555"
OTHER_ID = "99999999-2222-3333-4444-555555555555"


def test_uuid_is_never_remapped_by_an_alias():
    AliasManager().set_alias(REAL_ID, OTHER_ID)

    assert AliasManager().resolve(REAL_ID) == REAL_ID


def test_unknown_id_does_not_match_a_title_containing_it():
    client = MagicMock()
    client.list_notebooks.return_value = [SimpleNamespace(id=OTHER_ID, title=f"copy of {REAL_ID}")]

    with pytest.raises(NotFoundError):
        chats._resolve_notebook(client, REAL_ID)


def test_tags_saved_under_an_alias_move_to_the_notebook_id():
    smart_select.tag_add("ai", ["old"])
    smart_select.tag_add(REAL_ID, ["new"])

    smart_select.migrate_tag_key("ai", REAL_ID)

    entries = smart_select.tag_list()["entries"]
    assert [(e["notebook_id"], e["tags"]) for e in entries] == [(REAL_ID, ["new", "old"])]
