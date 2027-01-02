"""JSON Schema sozlesmeleri (tek dogruluk kaynagi); `cli schema` ile diske yazilir."""
import json
import os

SCHEMA_VERSION = "ig-book-schema-1.0.0"
BCP47 = "^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-[A-Za-z]{2}|-[0-9]{3})?$"
SHA = "^[a-f0-9]{64}$"
DATE = "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
ID = "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
CONTENT_KINDS = ["original_text", "facsimile", "translation", "commentary", "mixed_translation_commentary"]
WORK_TYPES = ["quran_original", "hadith", "tafsir", "scholarly_opinion", "reference", "translation", "other"]
MODES = ["digital", "download", "print", "listen"]
FORMATS = ["pdf", "epub", "html", "wav", "mp3"]
MIMES = ["application/pdf", "application/epub+zip", "text/html", "audio/wav", "audio/mpeg"]
RIGHT_STATUSES = ["granted", "denied", "missing", "expired", "disputed"]

LANGUAGE = {
    "type": "object",
    "additionalProperties": False,
    "required": ["bcp47", "iso639_3", "script", "direction"],
    "properties": {
        "bcp47": {
            "type": "string",
            "pattern": "^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-[A-Za-z]{2}|-[0-9]{3})?$"
        },
        "iso639_3": {
            "type": "string",
            "pattern": "^[a-z]{3}$"
        },
        "script": {
            "type": "string",
            "pattern": "^[A-Z][a-z]{3}$"
        },
        "direction": {
            "enum": ["ltr", "rtl"]
        }
    }
}
CONTRIBUTOR = {
    "type": "object",
    "additionalProperties": False,
    "required": ["contributor_id", "name", "role"],
    "properties": {
        "contributor_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "name": {
            "type": "string",
            "minLength": 2,
            "maxLength": 200
        },
        "role": {
            "enum": ["author", "translator", "editor", "compiler", "narrator", "reviewer"]
        },
        "death_year": {
            "type": ["integer", "null"]
        },
        "native_language": {
            "type": ["string", "null"],
            "pattern": "^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-[A-Za-z]{2}|-[0-9]{3})?$"
        }
    }
}
RIGHT_RECORD = {
    "type": "object",
    "additionalProperties": False,
    "required": ["status", "holder", "evidence_ref", "decided_at"],
    "properties": {
        "status": {
            "enum": ["granted", "denied", "missing", "expired", "disputed"]
        },
        "holder": {
            "type": ["string", "null"],
            "maxLength": 200
        },
        "license_id": {
            "type": ["string", "null"],
            "maxLength": 120
        },
        "evidence_ref": {
            "type": ["string", "null"],
            "maxLength": 400
        },
        "decided_at": {
            "type": ["string", "null"],
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
        },
        "expires_at": {
            "type": ["string", "null"],
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
        },
        "scope": {
            "type": "array",
            "items": {
                "enum": ["digital", "download", "print", "listen"]
            }
        },
        "synthetic": {
            "type": "boolean"
        },
        "notes": {
            "type": "string",
            "maxLength": 600
        }
    }
}
RIGHTS = {
    "type": "object",
    "additionalProperties": False,
    "required": ["redistribution", "translation", "scholarly", "audio"],
    "properties": {
        "redistribution": RIGHT_RECORD,
        "translation": RIGHT_RECORD,
        "scholarly": RIGHT_RECORD,
        "audio": RIGHT_RECORD
    }
}
WORK = {
    "type": "object",
    "additionalProperties": False,
    "required": ["work_id", "title", "work_type", "original_language", "authors", "catalog_only"],
    "properties": {
        "work_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "title": {
            "type": "string",
            "minLength": 2,
            "maxLength": 300
        },
        "work_type": {
            "enum": ["quran_original", "hadith", "tafsir", "scholarly_opinion", "reference", "translation", "other"]
        },
        "original_language": LANGUAGE,
        "authors": {
            "type": "array",
            "minItems": 1,
            "items": CONTRIBUTOR
        },
        "composed_year": {
            "type": ["integer", "null"]
        },
        "composed_year_hijri": {
            "type": ["integer", "null"]
        },
        "is_translation_of": {
            "type": ["string", "null"],
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "catalog_only": {
            "type": "boolean"
        },
        "notes": {
            "type": "string",
            "maxLength": 800
        }
    }
}
VOLUME = {
    "type": "object",
    "additionalProperties": False,
    "required": ["volume_id", "number", "page_count"],
    "properties": {
        "volume_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "number": {
            "type": "integer",
            "minimum": 1
        },
        "page_count": {
            "type": "integer",
            "minimum": 1
        }
    }
}
EDITION = {
    "type": "object",
    "additionalProperties": False,
    "required": ["edition_id", "work_id", "edition_statement", "publisher", "language", "content_kind", "volumes", "archive_id", "source_url", "rights"],
    "properties": {
        "edition_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "work_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "edition_statement": {
            "type": "string",
            "minLength": 3,
            "maxLength": 300
        },
        "edition_number": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "publication_year": {
            "type": ["integer", "null"]
        },
        "publisher": {
            "type": "string",
            "minLength": 2,
            "maxLength": 200
        },
        "translators": {
            "type": "array",
            "items": CONTRIBUTOR
        },
        "editors": {
            "type": "array",
            "items": CONTRIBUTOR
        },
        "language": LANGUAGE,
        "content_kind": {
            "enum": ["original_text", "facsimile", "translation", "commentary", "mixed_translation_commentary"]
        },
        "volumes": {
            "type": "array",
            "minItems": 1,
            "items": VOLUME
        },
        "archive_id": {
            "type": "string",
            "minLength": 3,
            "maxLength": 120
        },
        "source_url": {
            "type": "string",
            "pattern": "^https://"
        },
        "source_retrieved_at": {
            "type": ["string", "null"],
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
        },
        "rights": RIGHTS,
        "notes": {
            "type": "string",
            "maxLength": 800
        }
    }
}
CHAPTER = {
    "type": "object",
    "additionalProperties": False,
    "required": ["chapter_id", "title"],
    "properties": {
        "chapter_id": {
            "type": "string",
            "minLength": 1,
            "maxLength": 80
        },
        "title": {
            "type": "string",
            "minLength": 1,
            "maxLength": 300
        },
        "href": {
            "type": ["string", "null"],
            "maxLength": 300
        },
        "page_start": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "page_end": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "start_ms": {
            "type": ["integer", "null"],
            "minimum": 0
        },
        "end_ms": {
            "type": ["integer", "null"],
            "minimum": 0
        }
    }
}
PRINT_SPEC = {
    "type": "object",
    "additionalProperties": False,
    "required": ["trim_mm", "bleed_mm", "binding", "page_order", "required_ppi"],
    "properties": {
        "trim_mm": {
            "type": "array",
            "minItems": 2,
            "maxItems": 2,
            "items": {
                "type": "number",
                "minimum": 50,
                "maximum": 500
            }
        },
        "bleed_mm": {
            "type": "number",
            "minimum": 0,
            "maximum": 10
        },
        "binding": {
            "enum": ["perfect", "saddle", "sewn", "hardcover"]
        },
        "page_order": {
            "enum": ["sequential", "signatures"]
        },
        "signature_size": {
            "type": ["integer", "null"],
            "minimum": 4
        },
        "required_ppi": {
            "type": "integer",
            "minimum": 150,
            "maximum": 1200
        },
        "fonts_embedded_required": {
            "type": "boolean"
        }
    }
}
AUDIO_SPEC = {
    "type": "object",
    "additionalProperties": False,
    "required": ["source_edition_id", "narrator", "native_review"],
    "properties": {
        "source_edition_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "source_edition_sha256": {
            "type": ["string", "null"],
            "pattern": "^[a-f0-9]{64}$"
        },
        "narrator": {
            "type": "string",
            "minLength": 2,
            "maxLength": 200
        },
        "declared_duration_ms": {
            "type": ["integer", "null"],
            "minimum": 0
        },
        "native_review": {
            "type": "object",
            "additionalProperties": False,
            "required": ["status", "reviewer", "reviewer_native_language", "reviewed_at"],
            "properties": {
                "status": {
                    "enum": ["verified", "disputed", "failed", "missing"]
                },
                "reviewer": {
                    "type": ["string", "null"],
                    "maxLength": 200
                },
                "reviewer_native_language": {
                    "type": ["string", "null"],
                    "pattern": "^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-[A-Za-z]{2}|-[0-9]{3})?$"
                },
                "reviewed_at": {
                    "type": ["string", "null"],
                    "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
                },
                "report_ref": {
                    "type": ["string", "null"],
                    "maxLength": 400
                },
                "synthetic": {
                    "type": "boolean"
                }
            }
        }
    }
}
ASSET = {
    "type": "object",
    "additionalProperties": False,
    "required": ["asset_id", "edition_id", "volume_id", "mode", "path", "format", "declared_mime", "declared_sha256", "declared_bytes", "version", "language"],
    "properties": {
        "asset_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "edition_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "volume_id": {
            "type": "string",
            "pattern": "^[A-Z]{1,3}-[A-Za-z0-9][A-Za-z0-9._-]{1,60}$"
        },
        "mode": {
            "enum": ["digital", "download", "print", "listen"]
        },
        "path": {
            "type": ["string", "null"],
            "maxLength": 240
        },
        "format": {
            "enum": ["pdf", "epub", "html", "wav", "mp3"]
        },
        "declared_mime": {
            "enum": ["application/pdf", "application/epub+zip", "text/html", "audio/wav", "audio/mpeg"]
        },
        "declared_sha256": {
            "type": ["string", "null"],
            "pattern": "^[a-f0-9]{64}$"
        },
        "declared_bytes": {
            "type": ["integer", "null"],
            "minimum": 0
        },
        "version": {
            "type": "string",
            "minLength": 1,
            "maxLength": 40
        },
        "language": LANGUAGE,
        "chapters": {
            "type": "array",
            "items": CHAPTER
        },
        "declared_page_count": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "native_capture_ppi": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "upscaled": {
            "type": "boolean"
        },
        "print": PRINT_SPEC,
        "audio": AUDIO_SPEC,
        "catalog_only": {
            "type": "boolean"
        },
        "synthetic": {
            "type": "boolean"
        },
        "notes": {
            "type": "string",
            "maxLength": 800
        }
    }
}
LANGUAGE_REGISTRY = {
    "type": "object",
    "additionalProperties": False,
    "required": ["source", "languages"],
    "properties": {
        "source": {
            "type": "string",
            "minLength": 3,
            "maxLength": 300
        },
        "fixture": {
            "type": "boolean"
        },
        "not_a_real_language_list": {
            "type": "boolean"
        },
        "languages": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "additionalProperties": True,
                "required": ["project_language_id", "bcp47", "iso639_3", "script", "direction"],
                "properties": {
                    "project_language_id": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 64
                    },
                    "bcp47": {
                        "type": "string",
                        "pattern": "^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-[A-Za-z]{2}|-[0-9]{3})?$"
                    },
                    "iso639_3": {
                        "type": "string",
                        "pattern": "^[a-z]{3}$"
                    },
                    "script": {
                        "type": "string",
                        "pattern": "^[A-Z][a-z]{3}$"
                    },
                    "direction": {
                        "enum": ["ltr", "rtl"]
                    }
                }
            }
        }
    }
}
BUNDLE = {
    "type": "object",
    "additionalProperties": False,
    "required": ["schema_version", "works", "editions", "assets"],
    "properties": {
        "schema_version": {
            "type": "string"
        },
        "synthetic_notice": {
            "type": "string"
        },
        "works": {
            "type": "array",
            "items": WORK
        },
        "editions": {
            "type": "array",
            "items": EDITION
        },
        "assets": {
            "type": "array",
            "items": ASSET
        }
    }
}
MATRIX = {
    "type": "object",
    "additionalProperties": True,
    "required": ["matrix_version", "entries"],
    "properties": {
        "matrix_version": {
            "type": "string"
        },
        "entries": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": True,
                "required": ["work_id", "edition_id", "language_bcp47", "state"],
                "properties": {
                    "work_id": {
                        "type": "string"
                    },
                    "edition_id": {
                        "type": "string"
                    },
                    "language_bcp47": {
                        "type": "string"
                    },
                    "state": {
                        "enum": ["planned", "in_progress", "completed", "blocked", "quarantined"]
                    },
                    "modes": {
                        "type": "array",
                        "items": {
                            "enum": ["digital", "download", "print", "listen"]
                        }
                    },
                    "evidence": {
                        "type": "array",
                        "items": {
                            "type": "object"
                        }
                    }
                }
            }
        }
    }
}

ALL_SCHEMAS = {
    "work": WORK,
    "edition": EDITION,
    "asset": ASSET,
    "language": LANGUAGE,
    "language_registry": LANGUAGE_REGISTRY,
    "bundle": BUNDLE,
    "matrix": MATRIX,
    "rights": RIGHTS,
    "chapter": CHAPTER,
    "print_spec": PRINT_SPEC,
    "audio_spec": AUDIO_SPEC,
}


def export(directory):
    os.makedirs(directory, exist_ok=True)
    written = []
    for name, schema in ALL_SCHEMAS.items():
        doc = dict(schema)
        doc["$schema"] = "https://json-schema.org/draft/2020-12/schema"
        doc["$id"] = "ig://book/schema/" + name
        doc["title"] = "ISLAMGLOBAL Q4 " + name
        path = os.path.join(directory, name + ".schema.json")
        with open(path, "w", encoding="utf-8") as h:
            h.write(json.dumps(doc, ensure_ascii=False, indent=2) + chr(10))
        written.append(path)
    return written
