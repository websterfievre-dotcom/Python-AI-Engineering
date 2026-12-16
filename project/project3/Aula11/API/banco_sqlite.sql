.open banco.db
.mode table

drop table if exists contas;

create table contas(
	id integer primary key autoincrement,
	nome char(50) not null,
	saldo real not null);

INSERT INTO contas VALUES (null, 'Cliente 1', 100);
INSERT INTO contas VALUES (null, 'Cliente 2', 200);
INSERT INTO contas VALUES (null, 'Cliente 3', 300);
INSERT INTO contas VALUES (null, 'Cliente 4', 400);








