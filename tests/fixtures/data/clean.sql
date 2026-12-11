--
-- PostgreSQL database dump
--

SET statement_timeout = 0;
SET client_encoding = 'UTF8';

CREATE SCHEMA acme;


ALTER SCHEMA acme OWNER TO migrator;

SET default_tablespace = '';

--
-- Name: orders_orders; Type: TABLE; Schema: acme; Owner: migrator
--

CREATE TABLE acme.orders_orders (
    order_id bigint NOT NULL,
    placed_at timestamp with time zone NOT NULL
);


ALTER TABLE acme.orders_orders OWNER TO migrator;

ALTER TABLE acme.orders_orders ALTER COLUMN order_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_orders_order_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

CREATE TABLE acme.orders_line_items (
    line_item_id bigint NOT NULL,
    order_id bigint NOT NULL,
    line_item_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    quantity integer NOT NULL
);


ALTER TABLE acme.orders_line_items OWNER TO migrator;

ALTER TABLE acme.orders_line_items ALTER COLUMN line_item_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_line_items_line_item_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

CREATE TABLE acme.orders_dataset_headers (
    dataset_header_id bigint NOT NULL,
    primary_key text NOT NULL,
    group_name text NOT NULL,
    verbose_name text,
    sql text
);


ALTER TABLE acme.orders_dataset_headers OWNER TO migrator;

ALTER TABLE acme.orders_dataset_headers ALTER COLUMN dataset_header_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_dataset_headers_dataset_header_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

CREATE TABLE acme.orders_dataset_rows (
    dataset_row_id bigint NOT NULL,
    dataset_header_id bigint NOT NULL,
    foreign_key bigint NOT NULL,
    group_order integer,
    char1 text,
    char2 text,
    char3 text,
    char4 text,
    char5 text,
    num1 numeric,
    num2 numeric,
    num3 numeric,
    num4 numeric,
    num5 numeric,
    datetime1 timestamp with time zone,
    datetime2 timestamp with time zone,
    datetime3 timestamp with time zone,
    datetime4 timestamp with time zone,
    datetime5 timestamp with time zone,
    bool1 boolean,
    bool2 boolean,
    bool3 boolean,
    bool4 boolean,
    bool5 boolean,
    notes text
);


ALTER TABLE acme.orders_dataset_rows OWNER TO migrator;

ALTER TABLE acme.orders_dataset_rows ALTER COLUMN dataset_row_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_dataset_rows_dataset_row_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

CREATE VIEW acme.ordersv_custom_fields WITH (security_invoker='true') AS
 SELECT r.dataset_row_id AS custom_field_id,
    r.foreign_key AS order_id,
    r.char1 AS label,
    r.char2 AS value
   FROM (acme.orders_dataset_rows r
     JOIN acme.orders_dataset_headers h ON ((h.dataset_header_id = r.dataset_header_id)))
  WHERE (h.primary_key = 'custom_field_id'::text);


ALTER VIEW acme.ordersv_custom_fields OWNER TO migrator;

CREATE TABLE public.users (
    id text NOT NULL,
    email text NOT NULL
);


ALTER TABLE public.users OWNER TO migrator;

ALTER TABLE ONLY acme.orders_orders
    ADD CONSTRAINT orders_orders_pkey PRIMARY KEY (order_id);

ALTER TABLE ONLY acme.orders_line_items
    ADD CONSTRAINT orders_line_items_pkey PRIMARY KEY (line_item_id);

ALTER TABLE ONLY acme.orders_line_items
    ADD CONSTRAINT orders_line_items_line_item_uid_key UNIQUE (line_item_uid);

ALTER TABLE ONLY acme.orders_dataset_headers
    ADD CONSTRAINT orders_dataset_headers_pkey PRIMARY KEY (dataset_header_id);

ALTER TABLE ONLY acme.orders_dataset_headers
    ADD CONSTRAINT orders_dataset_headers_primary_key_key UNIQUE (primary_key);

ALTER TABLE ONLY acme.orders_dataset_rows
    ADD CONSTRAINT orders_dataset_rows_pkey PRIMARY KEY (dataset_row_id);

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);

CREATE INDEX orders_line_items_order_id_idx ON acme.orders_line_items USING btree (order_id);

CREATE INDEX orders_dataset_rows_dataset_header_id_idx ON acme.orders_dataset_rows USING btree (dataset_header_id);

CREATE INDEX orders_dataset_rows_foreign_key_idx ON acme.orders_dataset_rows USING btree (foreign_key);

ALTER TABLE ONLY acme.orders_line_items
    ADD CONSTRAINT orders_line_items_order_id_fkey FOREIGN KEY (order_id) REFERENCES acme.orders_orders(order_id);

ALTER TABLE ONLY acme.orders_dataset_rows
    ADD CONSTRAINT orders_dataset_rows_dataset_header_id_fkey FOREIGN KEY (dataset_header_id) REFERENCES acme.orders_dataset_headers(dataset_header_id);

GRANT USAGE ON SCHEMA acme TO app;

GRANT SELECT,INSERT,DELETE,UPDATE ON TABLE acme.orders_orders TO app;

GRANT SELECT,INSERT,DELETE,UPDATE ON TABLE acme.orders_line_items TO app;

GRANT SELECT ON TABLE acme.ordersv_custom_fields TO app;

--
-- PostgreSQL database dump complete
--
