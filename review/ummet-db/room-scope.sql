-- Apply ONLY after schema.sql in an isolated review instance.
SET ROLE ig_ummet_owner;
CREATE TABLE ig_ummet_review.room(
 id uuid PRIMARY KEY, active boolean NOT NULL DEFAULT true
);
CREATE TABLE ig_ummet_review.room_member(
 room_id uuid NOT NULL REFERENCES ig_ummet_review.room(id),
 actor_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 room_role text NOT NULL CHECK(room_role IN ('member','moderator')),
 active boolean NOT NULL DEFAULT true, PRIMARY KEY(room_id,actor_id)
);
CREATE TABLE ig_ummet_review.room_case(
 case_id uuid PRIMARY KEY REFERENCES ig_ummet_review.moderation_case(id),
 room_id uuid NOT NULL REFERENCES ig_ummet_review.room(id)
);
ALTER TABLE ig_ummet_review.room ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.room_member ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.room_case ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.room FORCE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.room_member FORCE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.room_case FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_room ON ig_ummet_review.room TO ig_ummet_owner USING(true) WITH CHECK(true);
CREATE POLICY owner_member ON ig_ummet_review.room_member TO ig_ummet_owner USING(true) WITH CHECK(true);
CREATE POLICY owner_room_case ON ig_ummet_review.room_case TO ig_ummet_owner USING(true) WITH CHECK(true);
-- This lock and check run in the same transaction as the moderation update.
CREATE FUNCTION ig_ummet_review.lock_room_member(p_room uuid,p_actor uuid,p_action text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE v_role text;DECLARE v_global_role text;
BEGIN
 IF p_action IS NULL OR p_action NOT IN ('create','report','decide','appeal','resolve') THEN RETURN false;END IF;
 PERFORM 1 FROM ig_ummet_review.room r WHERE r.id=p_room AND r.active FOR SHARE;
 IF NOT FOUND THEN RETURN false;END IF;
 SELECT m.room_role INTO v_role FROM ig_ummet_review.room_member m WHERE m.room_id=p_room AND m.actor_id=p_actor AND m.active FOR SHARE;
 IF NOT FOUND THEN RETURN false;END IF;
 SELECT a.role INTO v_global_role FROM ig_ummet_review.actor_registry a WHERE a.id=p_actor AND a.active FOR SHARE;
 IF NOT FOUND THEN RETURN false;END IF;
 IF p_action IN ('decide','resolve') AND (v_role<>'moderator' OR v_global_role<>'moderator') THEN RETURN false;END IF;
 RETURN true;
END $$;
CREATE FUNCTION ig_ummet_review.create_room_case(p_case uuid,p_room uuid,p_actor uuid,p_language text,p_message_revision bigint)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.lock_room_member(p_room,p_actor,'create') THEN RAISE EXCEPTION 'case denied';END IF;
 PERFORM * FROM ig_ummet_review.create_case(p_case,p_actor,p_language,p_message_revision);
 INSERT INTO ig_ummet_review.room_case(case_id,room_id) VALUES(p_case,p_room);
 RETURN QUERY SELECT c.revision,c.visibility FROM ig_ummet_review.moderation_case c WHERE c.id=p_case;
END $$;
CREATE FUNCTION ig_ummet_review.room_case_authorized(p_case uuid,p_actor uuid,p_action text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE v_room uuid;
BEGIN
 SELECT c.room_id INTO v_room FROM ig_ummet_review.room_case c WHERE c.case_id=p_case FOR SHARE;
 IF NOT FOUND THEN RETURN false;END IF;
 IF p_action='create' THEN RETURN false;END IF;
 RETURN ig_ummet_review.lock_room_member(v_room,p_actor,p_action);
END $$;
CREATE FUNCTION ig_ummet_review.room_transition(p_case uuid,p_actor uuid,p_revision bigint,p_action text,p_reason text DEFAULT NULL,p_outcome text DEFAULT NULL)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.room_case_authorized(p_case,p_actor,p_action) THEN RAISE EXCEPTION 'case denied';END IF;
 RETURN QUERY SELECT t.revision,t.visibility FROM ig_ummet_review.transition(p_case,p_actor,p_revision,p_action,p_reason,p_outcome) t;
END $$;
REVOKE ALL ON ALL TABLES IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
-- Old raw functions become uncallable by backend; no unbound/other-room shortcut.
GRANT EXECUTE ON FUNCTION ig_ummet_review.create_room_case(uuid,uuid,uuid,text,bigint) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.room_case_authorized(uuid,uuid,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.room_transition(uuid,uuid,bigint,text,text,text) TO ig_ummet_backend;
RESET ROLE;
