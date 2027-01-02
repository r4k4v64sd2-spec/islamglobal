-- Review only: verified Auth session state must be delivered by a trusted provisioner.
-- Apply after rate-guard.sql; do not deploy to unrelated Supabase.
SET ROLE ig_ummet_owner;
CREATE TABLE ig_ummet_review.session_registry(
 session_id uuid PRIMARY KEY,
 actor_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 expires_at timestamptz NOT NULL,
 revoked_at timestamptz
);
CREATE INDEX session_actor ON ig_ummet_review.session_registry(actor_id);
ALTER TABLE ig_ummet_review.session_registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.session_registry FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_session_registry ON ig_ummet_review.session_registry TO ig_ummet_owner USING(true) WITH CHECK(true);
-- Hold row share locks through each action transaction, serializing revocation
-- against writes. A completed revocation cannot pass future calls.
CREATE FUNCTION ig_ummet_review.lock_active_session(p_actor uuid,p_session uuid)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 PERFORM 1 FROM ig_ummet_review.actor_registry a WHERE a.id=p_actor AND a.active FOR SHARE;
 IF NOT FOUND THEN RETURN false; END IF;
 PERFORM 1 FROM ig_ummet_review.session_registry s
 WHERE s.session_id=p_session AND s.actor_id=p_actor AND s.revoked_at IS NULL
 AND s.expires_at>clock_timestamp() FOR SHARE;
 RETURN FOUND;
END $$;
CREATE FUNCTION ig_ummet_review.session_attempt(p_actor uuid,p_session uuid,p_action text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) THEN RETURN false; END IF;
 RETURN ig_ummet_review.consume_attempt(p_actor,p_action);
END $$;
CREATE FUNCTION ig_ummet_review.session_case_authorized(p_case uuid,p_actor uuid,p_session uuid,p_action text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) THEN RETURN false; END IF;
 RETURN ig_ummet_review.room_case_authorized(p_case,p_actor,p_action);
END $$;
CREATE FUNCTION ig_ummet_review.session_room_transition(p_case uuid,p_actor uuid,p_session uuid,p_revision bigint,p_action text,p_reason text DEFAULT NULL,p_outcome text DEFAULT NULL)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) THEN RAISE EXCEPTION 'session denied' USING ERRCODE='42501'; END IF;
 RETURN QUERY SELECT t.revision,t.visibility FROM ig_ummet_review.limited_room_transition(p_case,p_actor,p_revision,p_action,p_reason,p_outcome) t;
END $$;
CREATE FUNCTION ig_ummet_review.session_create_room_case(p_case uuid,p_room uuid,p_actor uuid,p_session uuid,p_language text,p_message_revision bigint)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_active_session(p_actor,p_session) THEN RAISE EXCEPTION 'session denied' USING ERRCODE='42501'; END IF;
 RETURN QUERY SELECT t.revision,t.visibility FROM ig_ummet_review.limited_create_room_case(p_case,p_room,p_actor,p_language,p_message_revision) t;
END $$;
REVOKE ALL ON ALL TABLES IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.lock_active_session(uuid,uuid) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_attempt(uuid,uuid,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_case_authorized(uuid,uuid,uuid,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_room_transition(uuid,uuid,uuid,bigint,text,text,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.session_create_room_case(uuid,uuid,uuid,uuid,text,bigint) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.prune_rate_buckets() TO ig_ummet_backend;
RESET ROLE;
