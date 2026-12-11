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
    bool5 boolean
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

-- One fault per rule the schema check holds, each on its own object.

CREATE SCHEMA other;

-- D1
CREATE TABLE other.orders_misplaced (
    misplaced_id bigint NOT NULL
);


ALTER TABLE other.orders_misplaced OWNER TO migrator;

ALTER TABLE other.orders_misplaced ALTER COLUMN misplaced_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME other.orders_misplaced_misplaced_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY other.orders_misplaced
    ADD CONSTRAINT orders_misplaced_pkey PRIMARY KEY (misplaced_id);

-- D2
CREATE TABLE acme.billing_invoices (
    invoice_id bigint NOT NULL
);


ALTER TABLE acme.billing_invoices OWNER TO migrator;

ALTER TABLE acme.billing_invoices ALTER COLUMN invoice_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.billing_invoices_invoice_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.billing_invoices
    ADD CONSTRAINT billing_invoices_pkey PRIMARY KEY (invoice_id);

-- D2, marked
CREATE TABLE acme.legacy_things (
    thing_id bigint NOT NULL
);


ALTER TABLE acme.legacy_things OWNER TO migrator;

ALTER TABLE acme.legacy_things ALTER COLUMN thing_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.legacy_things_thing_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.legacy_things
    ADD CONSTRAINT legacy_things_pkey PRIMARY KEY (thing_id);

COMMENT ON TABLE acme.legacy_things IS 'jig D2: the old app''s table, renamed when it moves';

-- D3
CREATE TABLE acme.orders_notes (
    body text NOT NULL,
    note_id bigint NOT NULL
);


ALTER TABLE acme.orders_notes OWNER TO migrator;

ALTER TABLE acme.orders_notes ALTER COLUMN note_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_notes_note_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_notes
    ADD CONSTRAINT orders_notes_pkey PRIMARY KEY (note_id);

-- D4
CREATE TABLE acme.orders_carts (
    basket_id bigint NOT NULL
);


ALTER TABLE acme.orders_carts OWNER TO migrator;

ALTER TABLE acme.orders_carts ALTER COLUMN basket_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_carts_basket_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_carts
    ADD CONSTRAINT orders_carts_pkey PRIMARY KEY (basket_id);

-- D5
CREATE TABLE acme.orders_books (
    book_id bigint NOT NULL,
    large_book_id text
);


ALTER TABLE acme.orders_books OWNER TO migrator;

ALTER TABLE acme.orders_books ALTER COLUMN book_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_books_book_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_books
    ADD CONSTRAINT orders_books_pkey PRIMARY KEY (book_id);

CREATE INDEX orders_books_large_book_id_idx ON acme.orders_books USING btree (large_book_id);

-- D6
CREATE TABLE acme.orders_shipments (
    shipment_id bigint NOT NULL,
    parent_order_id bigint NOT NULL
);


ALTER TABLE acme.orders_shipments OWNER TO migrator;

ALTER TABLE acme.orders_shipments ALTER COLUMN shipment_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_shipments_shipment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_shipments
    ADD CONSTRAINT orders_shipments_pkey PRIMARY KEY (shipment_id);

ALTER TABLE ONLY acme.orders_shipments
    ADD CONSTRAINT orders_shipments_parent_order_id_fkey FOREIGN KEY (parent_order_id) REFERENCES acme.orders_orders(order_id);

CREATE INDEX orders_shipments_parent_order_id_idx ON acme.orders_shipments USING btree (parent_order_id);

-- D7
CREATE TABLE acme.orders_payments (
    payment_id bigint NOT NULL,
    order_id bigint NOT NULL
);


ALTER TABLE acme.orders_payments OWNER TO migrator;

ALTER TABLE acme.orders_payments ALTER COLUMN payment_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_payments_payment_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_payments
    ADD CONSTRAINT orders_payments_pkey PRIMARY KEY (payment_id);

ALTER TABLE ONLY acme.orders_payments
    ADD CONSTRAINT orders_payments_order_id_fkey FOREIGN KEY (order_id) REFERENCES acme.orders_orders(order_id);

-- D10
CREATE TABLE acme.orders_unlisted (
    unlisted_id bigint NOT NULL
);


ALTER TABLE acme.orders_unlisted OWNER TO migrator;

ALTER TABLE acme.orders_unlisted ALTER COLUMN unlisted_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_unlisted_unlisted_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_unlisted
    ADD CONSTRAINT orders_unlisted_pkey PRIMARY KEY (unlisted_id);

-- D13
CREATE TABLE acme.orders_tags (
    tag_id bigint NOT NULL,
    dataset_row_id bigint NOT NULL
);


ALTER TABLE acme.orders_tags OWNER TO migrator;

ALTER TABLE acme.orders_tags ALTER COLUMN tag_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME acme.orders_tags_tag_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

ALTER TABLE ONLY acme.orders_tags
    ADD CONSTRAINT orders_tags_pkey PRIMARY KEY (tag_id);

ALTER TABLE ONLY acme.orders_tags
    ADD CONSTRAINT orders_tags_dataset_row_id_fkey FOREIGN KEY (dataset_row_id) REFERENCES acme.orders_dataset_rows(dataset_row_id);

CREATE INDEX orders_tags_dataset_row_id_idx ON acme.orders_tags USING btree (dataset_row_id);

-- D14: the pair's rows lack `notes`; a marker never silences a tier 1 rule
COMMENT ON TABLE acme.orders_dataset_rows IS 'jig D14: no notes here';

-- D18
GRANT TRUNCATE ON TABLE acme.orders_line_items TO app;

