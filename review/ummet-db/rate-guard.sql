-- Private review migration; apply after room-scope.sql, never on production.
SET ROLE ig_ummet_owner;
CREATE TABLE ig_ummet_review.rate_bucket(
 actor_id uuid NOT NULL REFERENCES ig_ummet_review.actor_registry(id),
 phase text NOT NULL CHECK(phase IN ('attempt','write')),
 action text NOT NULL CHECK(action IN ('create','report','appeal','decide','resolve')),
 bucket bigint NOT NULL, hits integer NOT NULL CHECK(hits BETWEEN 1 AND 12),
 PRIMARY KEY(actor_id,phase,action,bucket)
);
CREATE INDEX rate_bucket_expiry ON ig_ummet_review.rate_bucket(bucket);
ALTER TABLE ig_ummet_review.rate_bucket ENABLE ROW LEVEL SECURITY;
ALTER TABLE ig_ummet_review.rate_bucket FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_rate_bucket ON ig_ummet_review.rate_bucket TO ig_ummet_owner USING(true) WITH CHECK(true);
CREATE FUNCTION ig_ummet_review.take_rate(p_actor uuid,p_phase text,p_action text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE v_limit integer;DECLARE v_bucket bigint;DECLARE v_hits integer;
BEGIN
 IF p_phase IS NULL OR p_phase NOT IN ('attempt','write') THEN RETURN false;END IF;
 v_limit:=CASE p_action WHEN 'create' THEN 8 WHEN 'report' THEN 10 WHEN 'appeal' THEN 5 WHEN 'decide' THEN 12 WHEN 'resolve' THEN 12 ELSE NULL END;
 IF v_limit IS NULL THEN RETURN false;END IF;
 PERFORM 1 FROM ig_ummet_review.actor_registry a WHERE a.id=p_actor AND a.active FOR SHARE;
 IF NOT FOUND THEN RETURN false;END IF;
 v_bucket:=floor(extract(epoch FROM clock_timestamp())/60)::bigint;
 INSERT INTO ig_ummet_review.rate_bucket AS b(actor_id,phase,action,bucket,hits)
 VALUES(p_actor,p_phase,p_action,v_bucket,1)
 ON CONFLICT(actor_id,phase,action,bucket) DO UPDATE SET hits=b.hits+1 WHERE b.hits<v_limit
 RETURNING hits INTO v_hits;
 RETURN v_hits IS NOT NULL;
END $$;
-- Each authenticated attempt is charged in a separate committed statement,
-- even if later authorization or the moderation transaction fails.
CREATE FUNCTION ig_ummet_review.consume_attempt(p_actor uuid,p_action text)
RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path='' AS $$
 SELECT ig_ummet_review.take_rate(p_actor,'attempt',p_action);
$$;
-- Defense in depth: a caller cannot bypass the write cap through the old raw RPC.
CREATE FUNCTION ig_ummet_review.limited_room_transition(p_case uuid,p_actor uuid,p_revision bigint,p_action text,p_reason text DEFAULT NULL,p_outcome text DEFAULT NULL)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.take_rate(p_actor,'write',p_action) THEN RAISE EXCEPTION 'write rate denied' USING ERRCODE='54000';END IF;
 RETURN QUERY SELECT t.revision,t.visibility FROM ig_ummet_review.room_transition(p_case,p_actor,p_revision,p_action,p_reason,p_outcome) t;
END $$;
CREATE FUNCTION ig_ummet_review.limited_create_room_case(p_case uuid,p_room uuid,p_actor uuid,p_language text,p_message_revision bigint)
RETURNS TABLE(revision bigint,visibility text) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT ig_ummet_review.take_rate(p_actor,'write','create') THEN RAISE EXCEPTION 'write rate denied' USING ERRCODE='54000';END IF;
 RETURN QUERY SELECT t.revision,t.visibility FROM ig_ummet_review.create_room_case(p_case,p_room,p_actor,p_language,p_message_revision) t;
END $$;
-- Bounded housekeeping, no arbitrary cutoff supplied by a client.
CREATE FUNCTION ig_ummet_review.prune_rate_buckets()
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE n integer;
BEGIN
 WITH old AS (SELECT actor_id,phase,action,bucket FROM ig_ummet_review.rate_bucket
 WHERE bucket<floor(extract(epoch FROM clock_timestamp())/60)::bigint-1440
 ORDER BY bucket,actor_id,phase,action LIMIT 1000 FOR UPDATE SKIP LOCKED)
 DELETE FROM ig_ummet_review.rate_bucket b USING old o
 WHERE (b.actor_id,b.phase,b.action,b.bucket)=(o.actor_id,o.phase,o.action,o.bucket);
 GET DIAGNOSTICS n=ROW_COUNT;RETURN n;
END $$;
REVOKE ALL ON ALL TABLES IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA ig_ummet_review FROM PUBLIC,ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.consume_attempt(uuid,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.room_case_authorized(uuid,uuid,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.limited_room_transition(uuid,uuid,bigint,text,text,text) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.limited_create_room_case(uuid,uuid,uuid,text,bigint) TO ig_ummet_backend;
GRANT EXECUTE ON FUNCTION ig_ummet_review.prune_rate_buckets() TO ig_ummet_backend;
RESET ROLE;
