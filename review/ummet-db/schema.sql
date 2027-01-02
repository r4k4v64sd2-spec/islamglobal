-- ISLAMGLOBAL review-only private database prototype. DO NOT apply to existing production.
-- Roles must be provisioned by the deployment owner, not granted to anon/authenticated.
CREATE ROLE ig_ummet_owner NOLOGIN NOINHERIT;
CREATE ROLE ig_ummet_backend NOLOGIN NOINHERIT;
CREATE SCHEMA ig_ummet_review AUTHORIZATION ig_ummet_owner;
REVOKE ALL ON SCHEMA ig_ummet_review FROM PUBLIC;
SET ROLE ig_ummet_owner;
ALTER DEFAULT PRIVILEGES IN SCHEMA ig_ummet_review REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
CREATE TABLE ig_ummet_review.language_registry (id text PRIMARY KEY CHECK(id ~ '^[a-z]{3}$'));
CREATE TABLE ig_ummet_review.actor_registry (
 id uuid PRIMARY KEY, role text NOT NULL CHECK(role IN ('member','moderator')),
 active boolean NOT NULL DEFAULT true
);
CREATE TABLE ig_ummet_review.moderation_case (
 id uuid PRIMARY KEY, author_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 language_id text NOT NULL REFERENCES ig_ummet_review.language_registry(id),
 message_revision bigint NOT NULL CHECK(message_revision>=1),
 revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0),
 visibility text NOT NULL DEFAULT 'visible' CHECK(visibility IN ('visible','hidden')),
 decided_by uuid REFERENCES ig_ummet_review.actor_registry(id),
 decision text CHECK(decision IN ('retain','hide')),
 appeal_pending boolean NOT NULL DEFAULT false,
 resolved_by uuid REFERENCES ig_ummet_review.actor_registry(id)
);
CREATE TABLE ig_ummet_review.moderation_event (
 case_id uuid NOT NULL REFERENCES ig_ummet_review.moderation_case(id),
 revision bigint NOT NULL CHECK(revision>=1), actor_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 event_type text NOT NULL CHECK(event_type IN ('report','decide','appeal','resolve')),
 reason text CHECK(reason IN ('abuse','spam','privacy','religious_misrepresentation','other')),
 outcome text CHECK(outcome IN ('retain','hide')), PRIMARY KEY(case_id,revision)
);
CREATE UNIQUE INDEX ig_ummet_one_report ON ig_ummet_review.moderation_event(case_id,actor_id) WHERE event_type='report';
ALTER TABLE ig_ummet_review.language_registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.actor_registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.moderation_case ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.moderation_event ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.language_registry FORCE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.actor_registry FORCE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.moderation_case FORCE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.moderation_event FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_languages ON ig_ummet_review.language_registry TO ig_ummet_owner USING (true) WITH CHECK(true);
CREATE POLICY owner_actors ON ig_ummet_review.actor_registry TO ig_ummet_owner USING (true) WITH CHECK(true);
CREATE POLICY owner_cases ON ig_ummet_review.moderation_case TO ig_ummet_owner USING (true) WITH CHECK(true);
CREATE POLICY owner_events ON ig_ummet_review.moderation_event TO ig_ummet_owner USING (true) WITH CHECK(true);
-- actor comes ONLY from a verified backend session; never from untrusted request JSON.
CREATE FUNCTION ig_ummet_review.create_case(p_id uuid,p_actor uuid,p_language text,p_message_revision bigint)
RETURNS TABLE (revision bigint,visibility text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM ig_ummet_review.actor_registry a WHERE a.id=p_actor AND a.active) THEN
  RAISE EXCEPTION 'unverified actor';
 END IF;
 INSERT INTO ig_ummet_review.moderation_case(id,author_id,language_id,message_revision)
 VALUES(p_id,p_actor,p_language,p_message_revision);
 RETURN QUERY SELECT c.revision,c.visibility FROM ig_ummet_review.moderation_case c WHERE c.id=p_id;
END $$;
CREATE FUNCTION ig_ummet_review.transition(p_id uuid,p_actor uuid,p_expected_revision bigint,p_action text,p_reason text DEFAULT NULL,p_outcome text DEFAULT NULL)
RETURNS TABLE (revision bigint,visibility text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE c ig_ummet_review.moderation_case%ROWTYPE;
 DECLARE actor_role text;
 DECLARE had_report boolean;
BEGIN
 SELECT a.role INTO actor_role FROM ig_ummet_review.actor_registry a WHERE a.id=p_actor AND a.active;
 IF actor_role IS NULL THEN RAISE EXCEPTION 'unverified actor'; END IF;
 SELECT * INTO c FROM ig_ummet_review.moderation_case x WHERE x.id=p_id FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION 'unknown case'; END IF;
 IF p_expected_revision IS NULL OR p_expected_revision<>c.revision THEN RAISE EXCEPTION 'stale revision'; END IF;
 SELECT EXISTS(SELECT 1 FROM ig_ummet_review.moderation_event e WHERE e.case_id=p_id AND e.actor_id=p_actor AND e.event_type='report') INTO had_report;
 IF p_action='report' THEN
  IF p_actor=c.author_id OR had_report OR c.decided_by IS NOT NULL OR p_reason IS NULL OR p_outcome IS NOT NULL THEN RAISE EXCEPTION 'invalid report'; END IF;
 ELSIF p_action='decide' THEN
  IF actor_role<>'moderator' OR p_actor=c.author_id OR had_report OR c.decided_by IS NOT NULL
     OR NOT EXISTS(SELECT 1 FROM ig_ummet_review.moderation_event e WHERE e.case_id=p_id AND e.event_type='report')
     OR p_outcome IS NULL OR p_outcome NOT IN ('retain','hide') OR p_reason IS NULL THEN RAISE EXCEPTION 'independent decision required'; END IF;
  c.decided_by=p_actor; c.decision=p_outcome;c.visibility=CASE p_outcome WHEN 'hide' THEN 'hidden' ELSE 'visible' END;
 ELSIF p_action='appeal' THEN
  IF p_actor<>c.author_id OR c.decision IS DISTINCT FROM 'hide' OR c.appeal_pending OR c.resolved_by IS NOT NULL OR p_reason IS NOT NULL OR p_outcome IS NOT NULL THEN RAISE EXCEPTION 'appeal unavailable'; END IF;
  c.appeal_pending=true;
 ELSIF p_action='resolve' THEN
  IF actor_role<>'moderator' OR p_actor=c.author_id OR p_actor=c.decided_by OR had_report OR NOT c.appeal_pending OR c.resolved_by IS NOT NULL
    OR p_outcome IS NULL OR p_outcome NOT IN ('retain','hide') OR p_reason IS NULL THEN RAISE EXCEPTION 'independent appeal review required'; END IF;
  c.resolved_by=p_actor;c.appeal_pending=false;c.visibility=CASE p_outcome WHEN 'hide' THEN 'hidden' ELSE 'visible' END;
 ELSE RAISE EXCEPTION 'unsupported action';
 END IF;
 INSERT INTO ig_ummet_review.moderation_event(case_id,revision,actor_id,event_type,reason,outcome)
 VALUES(p_id,c.revision+1,p_actor,p_action,p_reason,p_outcome);
 UPDATE ig_ummet_review.moderation_case x SET revision=c.revision+1, visibility=c.visibility,
 decided_by=c.decided_by,decision=c.decision,appeal_pending=c.appeal_pending,resolved_by=c.resolved_by
 WHERE x.id=p_id;
 RETURN QUERY SELECT x.revision,x.visibility FROM ig_ummet_review.moderation_case x WHERE x.id=p_id;
END $$;
-- no direct table or event access for backend/client roles.
REVOKE ALL ON ALL TABLES IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
GRANT USAGE ON SCHEMA ig_ummet_review TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.create_case(uuid,uuid,text,bigint) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.transition(uuid,uuid,bigint,text,text,text) TO ig_ummet_backend;
RESET ROLE;
