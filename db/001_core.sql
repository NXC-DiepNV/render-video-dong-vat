-- MySQL 8.4. Baseline for Alembic. Apply once on an empty database.
-- Generate 36-character UUIDs in the application. Use UTC for each connection.
SET NAMES utf8mb4;
SET time_zone = '+00:00';

CREATE TABLE projects (
 id CHAR(36) PRIMARY KEY,
 name VARCHAR(180) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE episodes (
 id CHAR(36) PRIMARY KEY,
 project_id CHAR(36) NOT NULL,
 title VARCHAR(200) NOT NULL,
 latest_version INT UNSIGNED NOT NULL DEFAULT 1,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (project_id) REFERENCES projects(id),
 INDEX by_project (project_id,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE episode_versions (
 id CHAR(36) PRIMARY KEY,
 episode_id CHAR(36) NOT NULL,
 version_no INT UNSIGNED NOT NULL,
 request_json JSON NOT NULL,
 research_json JSON,
 story_json JSON,
 episode_json JSON,
 direction_json JSON,
 timeline_json JSON,
 evidence_json JSON,
 config_snapshot JSON NOT NULL,
 frozen_at DATETIME(6),
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY version_number (episode_id,version_no),
 FOREIGN KEY (episode_id) REFERENCES episodes(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE runs (
 id CHAR(36) PRIMARY KEY,
 version_id CHAR(36) NOT NULL,
 parent_run_id CHAR(36),
 idempotency_key CHAR(36) NOT NULL UNIQUE,
 request_hash CHAR(64) NOT NULL,
 origin_kind ENUM('create','retry','edit') NOT NULL,
 provider VARCHAR(40) NOT NULL,
 state ENUM('queued','researching','writing','planning','previewing','rendering','muxing','checking','ready','needs_sources','needs_asset','failed','cancelling','cancelled') NOT NULL,
 progress TINYINT UNSIGNED NOT NULL DEFAULT 0,
 scene_code CHAR(2),
 error_json JSON,
 cancel_requested BOOLEAN NOT NULL DEFAULT FALSE,
 lease_token CHAR(36),
 lease_until DATETIME(6),
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
 finished_at DATETIME(6),
 CHECK (progress <= 100),
 FOREIGN KEY (version_id) REFERENCES episode_versions(id),
 FOREIGN KEY (parent_run_id) REFERENCES runs(id),
 INDEX by_state (state,lease_until),
 INDEX by_date (created_at,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE run_steps (
 id CHAR(36) PRIMARY KEY,
 run_id CHAR(36) NOT NULL,
 stage VARCHAR(32) NOT NULL,
 scene_code CHAR(2) NOT NULL DEFAULT '00',
 attempt INT UNSIGNED NOT NULL,
 state ENUM('waiting','running','done','failed','cancelled','reused') NOT NULL,
 input_hash CHAR(64) NOT NULL,
 metrics_json JSON,
 error_json JSON,
 started_at DATETIME(6),
 ended_at DATETIME(6),
 UNIQUE KEY by_attempt (run_id,stage,scene_code,attempt),
 FOREIGN KEY (run_id) REFERENCES runs(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE artifacts (
 id CHAR(36) PRIMARY KEY,
 run_id CHAR(36) NOT NULL,
 kind VARCHAR(48) NOT NULL,
 scene_code CHAR(2) NOT NULL DEFAULT '00',
 file_key VARCHAR(512) NOT NULL,
 content_type VARCHAR(120) NOT NULL,
 bytes_count BIGINT UNSIGNED NOT NULL,
 sha256 CHAR(64) NOT NULL,
 metadata_json JSON,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY output_slot (run_id,kind,scene_code),
 FOREIGN KEY (run_id) REFERENCES runs(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE run_events (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 run_id CHAR(36) NOT NULL,
 event_type VARCHAR(40) NOT NULL,
 payload JSON NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (run_id) REFERENCES runs(id),
 INDEX event_stream (run_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE outbox (
 id CHAR(36) PRIMARY KEY,
 run_id CHAR(36) NOT NULL,
 stage VARCHAR(32) NOT NULL,
 delivery_no INT UNSIGNED NOT NULL DEFAULT 1,
 available_at DATETIME(6) NOT NULL,
 sent_at DATETIME(6),
 attempts INT UNSIGNED NOT NULL DEFAULT 0,
 UNIQUE KEY one_delivery (run_id,stage,delivery_no),
 FOREIGN KEY (run_id) REFERENCES runs(id),
 INDEX pending (sent_at,available_at),
 INDEX by_run (run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO projects(id,name) VALUES ('00000000-0000-4000-8000-000000000001','Phim động vật');
