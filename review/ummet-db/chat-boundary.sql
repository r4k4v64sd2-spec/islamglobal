-- Native isolated review only; apply after session-guard.sql. Not a production migration.
SET ROLE ig_ummet_owner;
CREATE TABLE ig_ummet_review.chat_message (
 id uuid PRIMARY KEY,
 room_id uuid NOT NULL REFERENCES ig_ummet_review.room(id),
 author_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 language_id text NOT NULL REFERENCES ig_ummet_review.language_registry(id),
 body text,
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>=1),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 deleted_at timestamptz,
 CHECK ((deleted_at IS NULL AND body IS NOT NULL AND length(btrim(body)) BETWEEN 1 AND 2000)
     OR (deleted_at IS NOT NULL AND body IS NULL))
);
CREATE INDEX chat_room_visible_order ON ig_ummet_review.chat_message(room_id,created_at,id) WHERE deleted_at IS NULL;
ALTER TABLE ig_ummet_review.chat_message ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.chat_message FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_chat ON ig_ummet_review.chat_message TO ig_ummet_owner USING(true) WITH CHECK(true);
-- Body returned as data only: clients must render plain text. No translation, download or external processing RPC.
CREATE FUNCTION ig_ummet_review.session_post_chat(p_id uuid,p_room uuid,p_actor uuid,p_session uuid,p_lang text,p_body text)
RETURNS bigint LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) OR NOT ig_ummet_review.lock_room_member(p_room,p_actor,'create') THEN
  RAISE EXCEPTION 'chat denied' USING ERRCODE='42501';
 END IF;
 IF p_lang IS NULL OR p_body IS NULL OR length(btrim(p_body)) NOT BETWEEN 1 AND 2000 THEN
  RAISE EXCEPTION 'invalid chat input' USING ERRCODE='22023';
 END IF;
 IF NOT EXISTS(SELECT 1 FROM ig_ummet_review.language_registry l WHERE l.id=p_lang) THEN
  RAISE EXCEPTION 'invalid chat language' USING ERRCODE='22023';
 END IF;
 IF NOT ig_ummet_review.take_rate(p_actor,'write','create') THEN
  RAISE EXCEPTION 'write limit' USING ERRCODE='54000';
 END IF;
 INSERT INTO ig_ummet_review.chat_message(id,room_id,author_id,language_id,body) VALUES(p_id,p_room,p_actor,p_lang,p_body);
 RETURN 1;
END $$;
CREATE FUNCTION ig_ummet_review.session_read_chat(p_room uuid,p_actor uuid,p_session uuid,p_target_language text,p_limit integer DEFAULT 30)
RETURNS TABLE(id uuid,revision bigint,source_language text,body text,is_mine boolean,translation_status text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) OR NOT ig_ummet_review.lock_room_member(p_room,p_actor,'report') THEN
  RAISE EXCEPTION 'chat denied' USING ERRCODE='42501';
 END IF;
 IF p_limit IS NULL OR p_limit NOT BETWEEN 1 AND 50 OR p_target_language IS NULL
 OR NOT EXISTS(SELECT 1 FROM ig_ummet_review.language_registry l WHERE l.id=p_target_language) THEN
  RAISE EXCEPTION 'invalid chat read' USING ERRCODE='22023';
 END IF;
 -- Deleted bodies are erased in the same transaction. No translation copies are accepted.
 RETURN QUERY SELECT c.id,c.revision,c.language_id,c.body,c.author_id=p_actor,
  CASE WHEN c.language_id=p_target_language THEN 'original'::text ELSE 'translation_blocked'::text END
 FROM ig_ummet_review.chat_message c
 WHERE c.room_id=p_room AND c.deleted_at IS NULL AND c.body IS NOT NULL
 ORDER BY c.created_at DESC,c.id DESC LIMIT p_limit FOR SHARE OF c;
END $$;
CREATE FUNCTION ig_ummet_review.session_delete_chat(p_id uuid,p_room uuid,p_actor uuid,p_session uuid,p_revision bigint)
RETURNS bigint LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE v bigint;
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) OR NOT ig_ummet_review.lock_room_member(p_room,p_actor,'create') THEN
  RAISE EXCEPTION 'chat denied' USING ERRCODE='42501';
 END IF;
 UPDATE ig_ummet_review.chat_message c SET deleted_at=clock_timestamp(),body=NULL,revision=c.revision+1
 WHERE c.id=p_id AND c.room_id=p_room AND c.author_id=p_actor AND c.deleted_at IS NULL AND c.revision=p_revision
 RETURNING c.revision INTO v;
 IF NOT FOUND THEN RAISE EXCEPTION 'chat denied or stale' USING ERRCODE='42501'; END IF;
 RETURN v;
END $$;
REVOKE ALL ON TABLE ig_ummet_review.chat_message FROM PUBLIC,ig_ummet_backend;
REVOKE ALL ON FUNCTION ig_ummet_review.session_post_chat(uuid,uuid,uuid,uuid,text,text) FROM PUBLIC;
REVOKE ALL ON FUNCTION ig_ummet_review.session_read_chat(uuid,uuid,uuid,text,integer) FROM PUBLIC;
REVOKE ALL ON FUNCTION ig_ummet_review.session_delete_chat(uuid,uuid,uuid,uuid,bigint) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_post_chat(uuid,uuid,uuid,uuid,text,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_read_chat(uuid,uuid,uuid,text,integer) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_delete_chat(uuid,uuid,uuid,uuid,bigint) TO ig_ummet_backend;
RESET ROLE;
