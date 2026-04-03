from __future__ import annotations

import argparse
import csv
import html
import logging
import os
import re
import shutil
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus
from urllib.request import Request, urlopen


LOGGER = logging.getLogger("organizador_teologico")
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".doc", ".epub", ".mobi", ".txt", ".rtf"}


@dataclass(frozen=True)
class Classification:
    area_code: str
    area_label: str
    subfolder: str
    confidence: str
    score: int = 0


@dataclass(frozen=True)
class ResearchResult:
    classification: Classification
    source_name: str
    source_url: str
    query: str


CATEGORY_RULES = {
    "01_BIBLICO": {
        "label": "BIBLICO",
        "area_keywords": [
            ("comentario biblico", 4),
            ("comentarios biblicos", 4),
            ("biblia de estudo", 4),
            ("exegese", 4),
            ("hermeneutica", 4),
            ("introducao biblica", 4),
            ("metodos de estudo biblico", 4),
            ("teologia biblica", 5),
            ("antigo testamento", 3),
            ("novo testamento", 3),
            ("hebraico biblico", 3),
            ("grego biblico", 3),
            ("lexico hebraico", 3),
            ("lexico grego", 3),
            ("personagens biblicos", 3),
        ],
        "subfolders": {
            "Comentarios_AT": [
                ("comentario at", 5),
                ("comentario do antigo testamento", 5),
                ("genesis", 4),
                ("exodo", 4),
                ("levitico", 4),
                ("numeros", 4),
                ("deuteronomio", 4),
                ("josue", 4),
                ("juizes", 4),
                ("rute", 4),
                ("1 samuel", 4),
                ("2 samuel", 4),
                ("1 reis", 4),
                ("2 reis", 4),
                ("1 cronicas", 4),
                ("2 cronicas", 4),
                ("esdras", 4),
                ("neemias", 4),
                ("ester", 4),
                ("jo", 4),
                ("salmos", 4),
                ("proverbios", 4),
                ("eclesiastes", 4),
                ("canticos", 4),
                ("isaias", 4),
                ("jeremias", 4),
                ("lamentacoes", 4),
                ("ezequiel", 4),
                ("daniel", 4),
                ("oseias", 4),
                ("joel", 4),
                ("amos", 4),
                ("obadias", 4),
                ("jonas", 4),
                ("miqueias", 4),
                ("naum", 4),
                ("habacuque", 4),
                ("sofonias", 4),
                ("ageu", 4),
                ("zacarias", 4),
                ("malaquias", 4),
                ("pentateuco", 4),
                ("antigo testamento", 3),
                ("factbook do at", 4),
            ],
            "Comentarios_NT": [
                ("comentario nt", 5),
                ("comentario do novo testamento", 5),
                ("mateus", 4),
                ("marcos", 4),
                ("lucas", 4),
                ("joao", 4),
                ("atos", 4),
                ("romanos", 4),
                ("1 corintios", 4),
                ("2 corintios", 4),
                ("corintios", 3),
                ("galatas", 4),
                ("efesios", 4),
                ("filipenses", 4),
                ("colossenses", 4),
                ("1 tessalonicenses", 4),
                ("2 tessalonicenses", 4),
                ("1 timoteo", 4),
                ("2 timoteo", 4),
                ("tito", 4),
                ("filemom", 4),
                ("hebreus", 4),
                ("tiago", 4),
                ("1 pedro", 4),
                ("2 pedro", 4),
                ("1 joao", 4),
                ("2 joao", 4),
                ("3 joao", 4),
                ("judas", 4),
                ("apocalipse", 4),
                ("novo testamento", 3),
                ("factbook nt", 4),
            ],
            "Hermeneutica": [
                ("hermeneutica", 5),
                ("exegese", 5),
                ("interpretacao biblica", 5),
                ("metodo historico gramatical", 5),
                ("sintaxe do hebraico biblico", 4),
                ("gramatica de hebraico biblico", 4),
                ("metodos de estudo biblico", 4),
            ],
            "Introducao_Biblica": [
                ("introducao biblica", 5),
                ("introducao ao antigo testamento", 5),
                ("introducao ao novo testamento", 5),
                ("panorama biblico", 4),
                ("panorama do antigo testamento", 5),
                ("panorama do novo testamento", 5),
                ("canon", 3),
                ("mundo do antigo testamento", 4),
                ("mundo do novo testamento", 4),
                ("hebraico biblico", 3),
                ("grego biblico", 3),
            ],
            "Teologia_Biblica": [
                ("teologia biblica", 6),
                ("historia da redencao", 5),
                ("teologia do antigo testamento", 5),
                ("teologia do novo testamento", 5),
            ],
        },
    },
    "02_DOUTRINARIO": {
        "label": "DOUTRINARIO",
        "area_keywords": [
            ("teologia sistematica", 6),
            ("sistematica", 4),
            ("doutrina", 4),
            ("doutrinario", 4),
        ],
        "subfolders": {
            "Bibliologia": [("bibliologia", 6), ("inspiracao das escrituras", 5), ("doutrina da escritura", 5)],
            "Teologia_Propria": [("teologia propria", 6), ("atributos de deus", 5), ("doutrina de deus", 5), ("trindade", 5)],
            "Cristologia": [("cristologia", 6), ("encarnacao", 5), ("duas naturezas de cristo", 5)],
            "Pneumatologia": [("pneumatologia", 6), ("espirito santo", 5), ("dons espirituais", 4)],
            "Antropologia": [("antropologia", 6), ("natureza humana", 5), ("pecado original", 5)],
            "Soteriologia": [("soteriologia", 6), ("salvacao", 4), ("justificacao", 5), ("regeneracao", 5), ("adocao", 5), ("perseveranca dos santos", 5)],
            "Eclesiologia": [("eclesiologia", 6), ("doutrina da igreja", 5), ("sacramentos", 4), ("batismo", 4), ("ceia do senhor", 4)],
            "Escatologia": [("escatologia", 6), ("amilenismo", 5), ("pos milenismo", 5), ("pre milenismo", 5), ("segunda vinda", 5), ("parusia", 5)],
        },
    },
    "03_HISTORICO": {
        "label": "HISTORICO",
        "area_keywords": [
            ("historia da igreja", 6),
            ("historia do cristianismo", 6),
            ("patristica", 5),
            ("igreja antiga", 5),
            ("idade media", 5),
            ("reforma", 4),
        ],
        "subfolders": {
            "Igreja_Primitiva": [("igreja primitiva", 6), ("igreja antiga", 6), ("patristica", 6), ("pais da igreja", 6)],
            "Idade_Media": [("idade media", 6), ("medieval", 5), ("escolastica", 5)],
            "Reforma": [("reforma protestante", 6), ("reformacao", 6), ("martinho lutero", 6), ("zwinglio", 5)],
            "Pos_Reforma": [("pos reforma", 6), ("ortodoxia reformada", 6), ("puritanismo ingles", 5), ("grandes despertamentos", 5)],
            "Historia_da_Igreja_no_Brasil": [("historia da igreja no brasil", 7), ("protestantismo brasileiro", 6), ("igreja no brasil", 5)],
        },
    },
    "04_REFORMADA": {
        "label": "REFORMADA",
        "area_keywords": [
            ("westminster", 6),
            ("catecismo", 5),
            ("confissao", 5),
            ("puritano", 5),
            ("reformado", 4),
            ("calvinismo", 5),
        ],
        "subfolders": {
            "Confissoes_e_Catecismos": [("westminster", 7), ("catecismo", 6), ("confissao", 6), ("canones de dort", 6), ("confissao belga", 6), ("tres formas de unidade", 6)],
            "Puritanos": [("puritano", 6), ("puritanos", 6), ("john owen", 5), ("thomas watson", 5), ("john bunyan", 5), ("richard baxter", 5), ("thomas brooks", 5)],
            "Reformadores": [("joao calvino", 6), ("calvino", 5), ("teodoro beza", 5), ("john knox", 5), ("reformadores", 5), ("martinho lutero", 4)],
            "Reformados_Contemporaneos": [("reformado", 5), ("rc sproul", 5), ("j i packer", 5), ("martyn lloyd jones", 5), ("john frame", 5), ("john piper", 4)],
        },
    },
    "05_PASTORAL": {
        "label": "PASTORAL",
        "area_keywords": [
            ("pregacao", 5),
            ("homiletica", 6),
            ("sermao", 4),
            ("ministerio pastoral", 5),
            ("aconselhamento biblico", 6),
            ("discipulado", 5),
            ("lideranca crista", 5),
            ("pastoral", 4),
        ],
        "subfolders": {
            "Pregacao": [("pregacao expositiva", 7), ("pregacao", 5), ("pregador", 5), ("ministerio da palavra", 6)],
            "Homiletica": [("homiletica", 7), ("sermao expositivo", 6), ("esboco de sermao", 5), ("sermoes", 4)],
            "Aconselhamento": [("aconselhamento biblico", 7), ("aconselhamento", 5), ("cura d almas", 6), ("cuidado pastoral", 5)],
            "Lideranca": [("lideranca crista", 6), ("lideranca", 5), ("pastorado", 5), ("ministerio pastoral", 6), ("identidade pastoral", 6)],
            "Discipulado": [("discipulado", 7), ("discipulo", 5), ("novos membros", 4)],
            "Administracao_Eclesiastica": [("administracao eclesiastica", 7), ("governo da igreja", 6), ("gestao ministerial", 6), ("manual do aspirante", 4)],
        },
    },
    "06_VIDA_CRISTA": {
        "label": "VIDA_CRISTA",
        "area_keywords": [
            ("oracao", 5),
            ("santidade", 5),
            ("devocional", 5),
            ("vida crista", 4),
            ("familia", 5),
            ("casamento", 5),
            ("contentamento", 4),
            ("integridade", 4),
            ("piedade", 4),
        ],
        "subfolders": {
            "Oracao": [("oracao", 7), ("orar", 5), ("intercessao", 5)],
            "Santidade": [("santidade", 7), ("mortificacao", 6), ("pureza", 4), ("pecado", 4)],
            "Devocionais": [("devocional", 7), ("meditacoes", 5), ("piedade", 5), ("dia a dia", 4), ("31 day devotionals", 5)],
            "Vida_Crista_Pratica": [("vida crista", 6), ("andar com deus", 6), ("disciplina espiritual", 5), ("contentamento", 5), ("integridade", 5), ("temperamento", 4)],
            "Familia": [("familia", 7), ("lar cristao", 6), ("pais e filhos", 6), ("filhos", 4)],
            "Casamento": [("casamento", 7), ("matrimonio", 6), ("esposo", 5), ("esposa", 5), ("divorcio", 4)],
        },
    },
    "07_APOLOGETICA": {
        "label": "APOLOGETICA",
        "subfolders": {},
        "area_keywords": [
            ("apologetica", 7),
            ("cosmovisao", 6),
            ("ateismo", 6),
            ("seitas", 6),
            ("heresias", 6),
            ("islam", 5),
            ("catolicismo romano", 5),
        ],
    },
    "08_MISSOES": {
        "label": "MISSOES",
        "subfolders": {},
        "area_keywords": [
            ("missoes", 7),
            ("missao", 4),
            ("missionario", 6),
            ("missiologia", 7),
            ("missao de deus", 8),
        ],
    },
}

CANONICAL_ROOTS = set(CATEGORY_RULES.keys()) | {"09_IDIOMAS", "99_A_CLASSIFICAR"}
KNOWN_SUBTHEMES = {
    "Geral",
    "Comentarios_AT",
    "Comentarios_NT",
    "Hermeneutica",
    "Introducao_Biblica",
    "Teologia_Biblica",
    "Bibliologia",
    "Teologia_Propria",
    "Cristologia",
    "Pneumatologia",
    "Antropologia",
    "Soteriologia",
    "Eclesiologia",
    "Escatologia",
    "Igreja_Primitiva",
    "Idade_Media",
    "Reforma",
    "Pos_Reforma",
    "Historia_da_Igreja_no_Brasil",
    "Confissoes_e_Catecismos",
    "Puritanos",
    "Reformadores",
    "Reformados_Contemporaneos",
    "Pregacao",
    "Homiletica",
    "Aconselhamento",
    "Lideranca",
    "Discipulado",
    "Administracao_Eclesiastica",
    "Oracao",
    "Santidade",
    "Devocionais",
    "Vida_Crista_Pratica",
    "Familia",
    "Casamento",
}


STOPWORDS = {
    "a",
    "ao",
    "as",
    "da",
    "das",
    "de",
    "do",
    "dos",
    "e",
    "em",
    "na",
    "nas",
    "no",
    "nos",
    "o",
    "os",
    "para",
    "por",
    "um",
    "uma",
}

NON_AUTHOR_HINTS = {
    "archive",
    "edicao",
    "editora",
    "ebook",
    "epub",
    "gratis",
    "livro",
    "logos",
    "modulo",
    "pdf",
    "pratica",
    "pronto",
    "serie",
    "volume",
    "vol",
}

PORTUGUESE_HINTS = {
    "acao",
    "aconselhamento",
    "amor",
    "biblico",
    "biblia",
    "catecismo",
    "cristo",
    "crista",
    "cristao",
    "deus",
    "fe",
    "filhos",
    "igreja",
    "livro",
    "missao",
    "oracao",
    "pastoral",
    "pregacao",
    "santidade",
    "teologia",
}

ENGLISH_HINTS = {
    "and",
    "answers",
    "biblical",
    "christian",
    "church",
    "doctrine",
    "faith",
    "god",
    "gospel",
    "guide",
    "heart",
    "history",
    "holy",
    "how",
    "life",
    "new",
    "old",
    "questions",
    "testament",
    "the",
    "truth",
    "way",
}

OLD_TESTAMENT_BOOK_MARKERS = {
    "genesis",
    "exodo",
    "exodus",
    "levitico",
    "leviticus",
    "numeros",
    "numbers",
    "deuteronomio",
    "deuteronomy",
    "josue",
    "joshua",
    "juizes",
    "judges",
    "rute",
    "ruth",
    "1 samuel",
    "2 samuel",
    "1 reis",
    "2 reis",
    "1 cronicas",
    "2 cronicas",
    "esdras",
    "ezra",
    "neemias",
    "nehemiah",
    "ester",
    "esther",
    "jo",
    "job",
    "salmos",
    "psalm",
    "psalms",
    "proverbios",
    "proverbs",
    "eclesiastes",
    "ecclesiastes",
    "canticos",
    "song of songs",
    "song of solomon",
    "isaias",
    "isaiah",
    "jeremias",
    "jeremiah",
    "lamentacoes",
    "lamentations",
    "ezequiel",
    "ezekiel",
    "daniel",
    "oseias",
    "hosea",
    "joel",
    "amos",
    "obadias",
    "obadiah",
    "jonas",
    "jonah",
    "miqueias",
    "micah",
    "naum",
    "nahum",
    "habacuque",
    "habakkuk",
    "sofonias",
    "zephaniah",
    "ageu",
    "haggai",
    "zacarias",
    "zechariah",
    "malaquias",
    "malachi",
}

NEW_TESTAMENT_BOOK_MARKERS = {
    "mateus",
    "matthew",
    "marcos",
    "mark",
    "lucas",
    "luke",
    "joao",
    "john",
    "atos",
    "acts",
    "romanos",
    "romans",
    "1 corintios",
    "first corinthians",
    "1 corinthians",
    "2 corintios",
    "second corinthians",
    "2 corinthians",
    "galatas",
    "galatians",
    "efesios",
    "ephesians",
    "filipenses",
    "philippians",
    "colossenses",
    "colossians",
    "1 tessalonicenses",
    "first thessalonians",
    "1 thessalonians",
    "2 tessalonicenses",
    "second thessalonians",
    "2 thessalonians",
    "1 timoteo",
    "first timothy",
    "1 timothy",
    "2 timoteo",
    "second timothy",
    "2 timothy",
    "tito",
    "titus",
    "filemom",
    "philemon",
    "hebreus",
    "hebrews",
    "tiago",
    "james",
    "1 pedro",
    "first peter",
    "1 peter",
    "2 pedro",
    "second peter",
    "2 peter",
    "1 joao",
    "first john",
    "1 john",
    "2 joao",
    "second john",
    "2 john",
    "3 joao",
    "third john",
    "3 john",
    "judas",
    "jude",
    "apocalipse",
    "revelation",
}

COMMENTARY_SERIES_MARKERS = {
    "commentary",
    "comentario",
    "expository",
    "exposition",
    "exegetical commentary",
    "teach the text",
    "for you",
    "simply explained",
    "hearing the message of",
    "message of",
    "gospel according to",
    "new american commentary",
    "new cambridge bible commentary",
    "anchor yale bible",
    "word biblical commentary",
    "reformed expository commentary",
    "baker exegetical commentary",
    "brazos theological commentary",
    "theological commentary",
    "niv application commentary",
    "nivac",
    "nac",
    "nicnt",
    "nicot",
    "nigtc",
    "tntc",
    "totc",
    "wbc",
    "ayb",
    "aybc",
    "becnt",
    "zecnt",
    "bst",
    "ptw",
    "rec",
    "conc",
    "otl",
    "fotl",
    "aotc",
    "int",
    "interpretation",
    "paedeia",
    "nccs",
    "sgbc",
    "thntc",
    "eec",
    "epsc",
    "ivpntc",
    "btcpc",
    "antc",
    "ncbc",
    "ecc",
    "shbc",
    "itc",
    "ebtc",
    "btcp",
    "eggnt",
    "bhgt",
    "bhgnt",
    "bbc",
    "bcot",
    "ttcs",
    "ubs",
    "ebc",
    "expositor's bc",
    "expositors bc",
    "expositor s bc",
    "ccec",
    "csc",
    "hk",
    "jps torah commentary",
    "dake",
}

COMMENTARY_EXCLUSION_MARKERS = {
    "theology of",
    "biblical theology",
    "handbook on the greek text",
    "exegetical summary",
    "manual biblico",
    "dictionary",
    "lexicon",
    "lexico",
    "grammar",
    "gramatica",
}

RESEARCH_SOURCES = [
    ("Amazon", "https://www.amazon.com.br/s?k={query}"),
    ("Mercado Livre", "https://lista.mercadolivre.com.br/{query}"),
    ("Cultura Cristã", "https://www.cep.org.br/?s={query}"),
    ("Editora Fiel", "https://editorafiel.com.br/?s={query}&post_type=product"),
    ("Editora Vida", "https://www.editoravida.com.br/?s={query}"),
    ("Editora Vida Nova", "https://www.vidanova.com.br/?s={query}&post_type=product"),
    ("Monergismo", "https://www.google.com/search?q=site%3Amonergismo.com+{query}"),
    ("Google Books", "https://books.google.com/books?q={query}"),
    ("Project Gutenberg", "https://www.gutenberg.org/ebooks/search/?query={query}"),
]

SPECIAL_TITLE_RULES = [
    ("a falha fatal da teologia", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("12 homens extraordinariamente", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a alegoria acerca das aliancas de deus", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("a breve vida de jonathan edwards", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("a cana machucada e o linho fumegante", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "alta", 18)),
    ("a ceia do senhor como um meio", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("a doutrina da eleicao", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "alta", 18)),
    ("a doutrina da descida de cristo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("a comunidade cativante", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("a filosofia da revelacao", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("a fe batista", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("a grande reconstrucao", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 12)),
    ("a guerra das espetaculos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a irracionalidade do naturalism", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("a guerra dos espetaculos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a irracionalidade do naturalismo", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("a malignidade de pecado", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("a essencia da simplicidade", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("alegria em deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("alegria na colheita", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("auto ilusao", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("acidentes nao castigos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a morte da razao", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 20)),
    ("a mortalidade", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a pratica biblico puritana", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("a racionalidade da revelacao divina especial", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("a soberania de deus na salvacao", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "alta", 18)),
    ("a trelica e a videira", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("a unidade dos atributos divinos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("a vida escondida", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("a vida no espirito", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Pneumatologia", "media", 14)),
    ("a verdade na pratica", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 20)),
    ("amado timoteo", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("amando a deus no mundo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("arrependimento", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 12)),
    ("as 95 teses e nos", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 14)),
    ("as 5 linguagens do amor dos adolescentes", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 20)),
    ("as cinco linguagens do amor dos adolescentes", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 20)),
    ("as bases biblicas para o batismo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("as bases biblicas para o batism", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("as parabolas de jesus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("atos estudos expositivos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("atos estudos expositivos r c sproul", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("atos estudos expositivos r c sproul", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("atos estudos expositivos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("atos para todos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("beginning with new testament greek", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("biblia e psique", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 12)),
    ("brado de vitoria", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 12)),
    ("catolicismo romano", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("casamentos transformados", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 14)),
    ("cave mais fundo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 12)),
    ("cinco pontos", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 12)),
    ("ch261 history of the doctrine of the trinity", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("commentary on genesis", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("com toda pureza", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("como saltar em seguranca para a eternidade", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("confirmacao da nossa fe", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("comentario de 1 corintios", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("como controlar a lingua", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("como ler teologia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 12)),
    ("como agradar a deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("como ler a biblia", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "media", 14)),
    ("comunhao com cristo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("comunhao com o deus trino", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("cristo em voce", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("cristo e tudo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("constituicao da igreja presbiteriana do brasil", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("estatuto da igreja presbiteriana", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("confissoes", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 12)),
    ("cristianismo e politica", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 12)),
    ("cuidando de quem cuida", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("visoes e ilusoes politicas", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("deus ou seja a natureza", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("celebration of sex", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 14)),
    ("escola dominical na pos verdade", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("manual da escola dominical", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("manual unificado das sociedades internas", Classification("05_PASTORAL", "PASTORAL", "Administracao_Eclesiastica", "alta", 18)),
    ("escola dominical", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("ebd", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("educacao crista", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("professor de escola dominical", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("professores de educacao crista", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("revista do professor", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("revista do aluno", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("treinamento editora crista evangelica", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("ministerio infantil fundamento e pratica", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("ministerio infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("culto infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("evangelismo infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("teologia para criancas e adolescentes", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("teologia para criancas", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("fazei discipulos", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("manual pratico para o culto infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("planejamento praticas para o ministerio infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("planejamento & praticas para o ministerio infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("didatica na educacao crista", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("adultos jovens e adolescentes editora crista evangelica treinamento", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("infantil editora crista evangelica treinamento", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("como dar aula na ebd", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("curso para lideres da ebd", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("o preparo do professor de escola biblica", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("socorro sou professor da escola biblica", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("ensinando com excelencia na escola dominical", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("desafios da educacao crista atual", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("boa ideias para professores de educacao crista", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("manual do professor eficaz", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("o poder do ministerio infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("firmando as bases do ministerio infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("o culto das criancas", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("metodos para o ensino infantil", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("minutosdemotivacaoprofessores", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("criancas levadas a cristo", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("pastoreando o coracao da crianca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("a crianca digital", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("criancas do reino", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("mantendo a crianca na igreja", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("sete necessidades basicas da crianca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("por que as criancas precisam da educacao crista", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("fazendo teologia de olho na crianca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("40 perguntas que todo cristao deveria saber responder", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("a preparacao de sermoes", Classification("05_PASTORAL", "PASTORAL", "Homiletica", "alta", 18)),
    ("ensinando para transformar vidas", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("a arte de pregar para criancas", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "alta", 18)),
    ("cristo en el antiguo testamento", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("creo en la evangelizacion", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("evangelizacao biblica", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("como evangelizar sem medo", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("entendendo a grande comissao", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("a grande comissao", Classification("08_MISSOES", "MISSOES", "", "media", 14)),
    ("manual biblico macarthur", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("manual popular de duvidas enigmas e contradicoes da biblia", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("dicionario de cristianismo e ciencia", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("principios de liturgia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("principios liturgia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("manual liturgico", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("adoracao reformada", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("adorando com o coracao", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("mordomia crista", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("mordomia ipb", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("licoes de mordomia", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("dizimos e ofertas sao para hoje", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("vida espiritual pelo dizimo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("trabalho descanso e dinheiro", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("nao sou meu", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("la justificacion por gracia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "alta", 18)),
    ("las bodas del cordero", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "alta", 18)),
    ("la guerra santa", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("preservando el honor del matrimonio", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "alta", 18)),
    ("early christian creeds", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "alta", 18)),
    ("historia de israel", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("manual do seminario de ciencias biblicas", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("serie herois da biblia josue", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("critical apparatus novum testamentum graece", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("who shall ascend the mountain", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("now and not yet", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("piercing leviathan", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("now my eyes have seen you", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("introduction biblical theology", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("from reconstruction to deconstruction", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("the journey of modern theology", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("exalting jesus in zephaniah", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("daniel apotc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("exodus hcot", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("exodus tjpstc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("exodus an exegetical commentar", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("deuteronomy ubc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("deuteronomy apotc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("deuteronomy jpstc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("reading deuteronomy", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("ezra and nehemiah thotc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("first and second kings a commentary", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("paul s letter to the philippians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("colossians philemon verse by verse", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("mark ntl", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("four views revised updated revelation", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("el espiritu y el cristo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("college monistry 101", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("as bem aventurancas", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("as bem aventurancas a w pink", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("caminhos da fe", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("cristianismo facilitado", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("despertamento espiritual", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("eccentric preachers", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 14)),
    ("children s ministry on purpose", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("depressao espiritual", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("vencendo a depress", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("eu quero morrer", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "alta", 18)),
    ("feminilidade radical", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("a feminilidade biblica", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("lord teach us to pray", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Oracao", "alta", 18)),
    ("manual do seminario de ciencias", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("manual presbiteriano", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("evangelizacion en la iglesia primitiva", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("livro de historias biblicas", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("o herege glorioso", Classification("03_HISTORICO", "HISTORICO", "Reforma", "alta", 18)),
    ("guido de bres", Classification("03_HISTORICO", "HISTORICO", "Reforma", "alta", 18)),
    ("pequeno manual de doutrinas bas", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 14)),
    ("o pacto da graca", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("a cessacao dos dons extra ordin", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Pneumatologia", "alta", 18)),
    ("dons espirituais", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Pneumatologia", "alta", 18)),
    ("os milagres de jesus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("socorro sou professor da escol", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("f f bruce philippians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("gary inrig i ii kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("job ubc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("holiness to the lord", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("matthew levering ezra nehemiah", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("four views revised updated", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("a biblia responde a 100 das maiores perguntas da vida", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("perguntas dificies de responder", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("conteudo programatico curricular ipb", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("escola biblica dominical", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("oracion", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Oracao", "media", 14)),
    ("a dispensacao do pacto", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("o que e teologia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 14)),
    ("polemicas na igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("servos ordenados", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("exaltando jesus em 1 e 2 tessal", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exodus saved for god s glory", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("daniel tpc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("igrejas em apuros", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("sete igrejas do apocalipse", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("depressu0e0o espiritual", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("apostolos augustus nicodemus", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("apostolos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("five festal garment", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("o prologo de joao como chave de leitura do cristo", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("documentacao agente liturgia ipb", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("a graca de deus no seu sofrimento", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("confiando em deus mesmo quando a vida nos golpeia", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("cada historia um tesouro", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("deixe deus controlar suas emocoes", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("cristoes em tempo integral", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("como sanar las divisiones", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("crying out for vindication", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("a falsa doutrina dos usos e costumes", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("1000 ilustracoes", Classification("05_PASTORAL", "PASTORAL", "Homiletica", "media", 14)),
    ("ilustracoes para enriquecer suas mensagens", Classification("05_PASTORAL", "PASTORAL", "Homiletica", "alta", 18)),
    ("ilustracoes para suas mensagens", Classification("05_PASTORAL", "PASTORAL", "Homiletica", "alta", 18)),
    ("ilustracoes vol 1", Classification("05_PASTORAL", "PASTORAL", "Homiletica", "media", 14)),
    ("biblia thompson temas em cadeia", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("juntos na escuridao", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "alta", 18)),
    ("cultura jovem global", Classification("08_MISSOES", "MISSOES", "", "alta", 18)),
    ("as roupas da mulher crista", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("a arte da guerra para mulheres cristas", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("101 caracteristicas do homem masculino", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a biblical history of israel", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("a historical and theological introduction the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("a theology of john s gospel and letters", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("a theology of john s gospel and", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("a survey of the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("an introduction to the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("introducing the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("discovering the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("a survey of the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("an introduction to the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("old testament survey", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("survey of old testament introduction", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("nelson s old testament survey", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("nelson s new testament survey", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("the new testament in antiquity", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("into the world of the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("the world of the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("behind the scenes of the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("bdag", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("nestle aland greek new testament", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("the new testament in greek", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("new testament textual criticism", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("old testament textual criticism", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("rethinking new testament textual criticism", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("fundamentals of new testament textual criticism", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("a guide to biblical commentaries and reference works", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "media", 14)),
    ("commentary on the gospel according to saint matthew", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the gospel of matthew", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("reading matthew a literary and theological commentary", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("matthew becnt", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("a commentary on the gospel of m", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("the gospel according to john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the gospel of john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the historical reliability of john s gospel", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("the acts of the apostles", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the message of acts", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("acts pillar new testament commentary", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the epistle to the thessalonians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letters to the thessalonians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the first and second letters to the thessalonians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 and 2 thessalonians through the centuries", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the first epistle to the corinthians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the first letter to the corinthians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 corinthians the word of the cross", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the epistle to the hebrews", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letter to the hebrews", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("commentary on the epistle to the hebrews", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 peter", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the epistles of peter and of jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letters of 2 peter and jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the epistles of john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letters to timothy and titus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the pastoral epistles", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exodus old and new", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("a new testament biblical theology", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("new testament theology magnifying god in christ", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("deuteronomy in the new testament", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("old testament theology", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("the message of the old testament", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("historical theology an introduction to christian doctrine", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("the story of christian theology", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("the christian tradition", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("a history of christian thought", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("a concise history of christian thought", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("christianity through the centuries", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("introduction to the history of christianity", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("doctrine and scripture in early christianity", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("the spirit of early christian thought", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("the formation of christian theology", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("the pursuit of god", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "alta", 18)),
    ("ben witherington iii new testament history", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("new testament history", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("r k harrison introduction to the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("introduction to the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("introducing the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("rolf a jacobson michael j chan introducing the old testamentent", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("roger e olson the mosaic of christian belief", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 14)),
    ("the mosaic of christian belief", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 14)),
    ("the new testament in the original greek", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("byzantine textform 2005", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("the new testamente in the original greek", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("users guide to the nestle aland 28 greek new testament", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("the historical reliability of the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("the letters to the colossians and to philemon", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letter to the philippians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("autism and the church bible theology and community", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("the biblical illustrator", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("i peter joseph s exell the biblical illustrator", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the christian educator s handbook on teaching", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("the christian educators handbook on teaching", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("leader s guide bill hill shepherding a child s heart", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("shepherding a childs heart", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("how to reach and teach children with add adhd", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("20 new ways of teaching the bible", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("introduction to christian education and formation", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("the power of story rediscovering the oldest most natural way to reach people for christ", Classification("08_MISSOES", "MISSOES", "", "media", 14)),
    ("the new testament history", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("historical and theological introduction", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("tt clark handbook to social identity in the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("now choose life theology and ethics in deuteronomy", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "alta", 18)),
    ("the christian educator s handbook on teaching", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("turning points decisive moments in the history of christianity", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("the message of kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("on the reliability of the old testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("leader s guide bill hill shepherding a child s heart", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("exploring the new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("escolha a vida", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 12)),
    ("eu sou chamado", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("eu sou o caminho a verdade e a vida", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("eu sou vol 1", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 18)),
    ("eu sou vol 2", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 18)),
    ("eu sou vol 3", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 18)),
    ("eu sou vol 4", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 18)),
    ("eu sou", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 16)),
    ("evening by evening", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "alta", 18)),
    ("evangelho para todos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 12)),
    ("cristianismo descomplicado", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("cristianismo puro e simples", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("contra celso", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("contra os academicos", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 12)),
    ("cosmovisoes em conflito", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("cidade de deus", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "alta", 18)),
    ("descansando em jesus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 12)),
    ("depressao espiritual", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("depressao e graca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("dictionary of biblical imagery", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("ego transformado", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("estudos biblicos doutrinarios", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 12)),
    ("fundamentos religiosos bavinck principium externum", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "alta", 18)),
    ("fundamentos da graca", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("fundatio", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("historical theology", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("history of dogma", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("graca irresistivel", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("depravacao total", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("expiacao limitada", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("livre arbitrio um escravo", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("uma defesa do calvinismo", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("justificacao pela fe", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("justificacao pela graca", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("o caminho da salvacao", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("an exegetical handbook at", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("an exegetical handbook nt", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("invitation to biblical interpretation", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("how to understand and apply the new testament", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("how to understand and apply the old testament", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("protestant biblical interpretation", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("fundamentos para exegese do novo testamento", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("fundamentos para exegese do antigo testamento", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("introducing biblical hermeneutics", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("a handbook of new testament exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("exegetical fallacies", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("old testament exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("new testament exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("how to read the bible for all its worth", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("the hermeneutical spiral", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("biblical exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("is there a meaning in this text", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("from hermeneutics to exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("elements of biblical exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("deep exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("biblical hermeneutics five views", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("introduction to biblical hermeneutics", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("introduction to biblical interpretation", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("a handbook to old testament exegesis", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "alta", 18)),
    ("art of biblical narrative", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "media", 14)),
    ("biblia hebraica stuttgartensia", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("apparatus criticus", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("old testament textual criticism", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("understanding bhs", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("bdag", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "alta", 18)),
    ("going deeper with new testament greek", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("habitos espirituais", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("haddon w robinson biblical preaching", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "alta", 18)),
    ("interprecao do pentateuco", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "media", 14)),
    ("interpretacao do pentateuco", Classification("01_BIBLICO", "BIBLICO", "Hermeneutica", "media", 14)),
    ("inteligencia humilhada", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("introducao biblico teologica", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("instruindo o coracao da crianca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("igreja simples", Classification("05_PASTORAL", "PASTORAL", "Administracao_Eclesiastica", "media", 14)),
    ("lado a lado", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("luto biblico", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("luz diaria", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("manual do aspirante", Classification("05_PASTORAL", "PASTORAL", "Administracao_Eclesiastica", "media", 12)),
    ("manual para novos membros", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 12)),
    ("conduzindo pequenos grupos", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("leading small groups", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("manuscritologia do novo testame", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("marcas de um evangelista", Classification("08_MISSOES", "MISSOES", "", "media", 14)),
    ("mais que vencedores", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("marco com spurgeon", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("melhor que no principio", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("moldando mentes e coracoes", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("morning by morning", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "alta", 18)),
    ("mulheres da biblia", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("o peregrino", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "alta", 18)),
    ("pecados aceitaveis", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "alta", 18)),
    ("perguntas dificeis de responder", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("personagens biblicos at", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 12)),
    ("practicing the way", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("prepare seus filhos contra os perigos do mundo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "alta", 18)),
    ("presbiterianismo para leigos", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("principia prolegomenos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "media", 14)),
    ("proverbios", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 12)),
    ("providencia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 12)),
    ("questioning islam", Classification("07_APOLOGETICA", "APOLOGETICA", "", "alta", 18)),
    ("recuperando se de um divorcio", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 14)),
    ("regra pastoral", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("suicidio e depressao", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("romans", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 12)),
    ("salmos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 12)),
    ("sam storms the beginners guide to spiritual gifts", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Pneumatologia", "media", 14)),
    ("sermoes para criancas", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 14)),
    ("sinclair b ferguson um coracao voltado para deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("soli deo gloria", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("sola scriptura", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("sombras de cristo", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("somos todos teologos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 12)),
    ("surpreendido por deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("temperamento controlado pelo espirito", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("temperamentos transformados", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("the doctrines that divide", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "alta", 18)),
    ("deliberadamente igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("the greek new testament", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("the baptist vision", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("the complete work of thomas boston", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("the holy bible", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 12)),
    ("the history of christian doctrines", Classification("02_DOUTRINARIO", "DOUTRINARIO", "", "media", 14)),
    ("the ruthless elimination of hurry", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("tomando decisoes segundo a vontade de deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "alta", 18)),
    ("triunfo da fe", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 12)),
    ("tulip", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("vida devocional na pratica", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "alta", 18)),
    ("vida e obra de j c ryle", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 12)),
    ("vigilia da noite", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("vivenciando o cristianismo autentico", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("vivendo em uniao com cristo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("vocabulos de deus", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("vigiai", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("vivo ou morto", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("voce quer um amigo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("atos estudos expositivos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("baptists and the christian tradition", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("colossians and philemon", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("creio no pai no filho e no es", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("da escritura sagrada", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "media", 14)),
    ("da parte de deus e na presenca de deus", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 14)),
    ("defesa e exposicao dos dez mand", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("deixados para tras", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("desejo e tolerancia", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("deus deseja salvar o reprobo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("deus e o mal", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("deus e seu decreto", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("deus esta presente", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("deus sem paixoes", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("deus e soberano", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("deuteronomio comentario exeget", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("dez mandamentos para a vida", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("disbioetica", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("do ceu cristo veio busca la", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("do pedobatismo ao credobatismo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("doze homens extraordinariamente", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("edificacao e beleza", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("educacao classica e educacao domiciliar", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("em defesa da educacao crista classica", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("encontrando presbiteros e diaconos fieis", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("ensinando o trivium", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("entendendo o jardim corretamente", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("entre os gigantes de deus", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("ephesians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("espiritualidade reformada", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("esv global study bible", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("examerao", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("expository thoughts on the gospel", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("fazendo a fe naufragar", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("fe sem fantasia", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("galatians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("garota gay bom deus", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("redeeming your time", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("master of one", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("joao wesley o evangelista", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("god has a name", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("hashtag fe", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("herois da fe", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("how i live by faith", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("imago dei", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("incomparavel", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("james", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("joao o evangelho em 3 minutos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("latest sermons", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 14)),
    ("live no lies", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("loveology", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 14)),
    ("oratoria para lideres religiosos", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 14)),
    ("os segredos do genesis", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("quando pecadores dizem sim", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 14)),
    ("servos ordenados visitacao", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("lutero sua vida e obra", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 14)),
    ("moises o legislador", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("nada me faltara", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("nada se acrescentara", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Bibliologia", "media", 12)),
    ("nas pegadas so cordeiro", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("neemias o reformador", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("novo cantico", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("nvi23", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 14)),
    ("o amor biblico e seus frutos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("o credo dos apostolos", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("o cabeca da igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("igreja forma e essencia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("igreja o evangelho visivel", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("o coracao dividido", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("o espinho na carne", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("o medo da morte", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("o que e orgulho", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("o cristao e a lei de deus", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("o ceu", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("o deus presente", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 14)),
    ("o dia do senhor", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("o diario de simonton", Classification("03_HISTORICO", "HISTORICO", "Historia_da_Igreja_no_Brasil", "media", 14)),
    ("o estranho no caminho de emaus", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("o exilio do corona virus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 12)),
    ("o evangelho de joao", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("o evangelho de lucas", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("o evangelho de marcos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("o evangelho de mateus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("o homem biblico", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("o homem como sacerdote em seu lar", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("o imperativo confessional", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("o legado de lutero", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 14)),
    ("o misterio de cristo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("o nascimento da reforma protest", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 14)),
    ("o pacto de obras", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("post reformation reformed dogmatics", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "alta", 18)),
    ("o pecado do racismo", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("o presbitero regente", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("o que estao ensinando aos nosso", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("o que pensais de roma", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("o que todo cristao precisa saber sobre justica social", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("o sabado", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("o sangue dos martires", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("o sermao do monte", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("o trabalho do coracao", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("os 5 pontos do calvinismo", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("os cinco pontos do calvinismo", Classification("04_REFORMADA", "REFORMADA", "Confissoes_e_Catecismos", "media", 14)),
    ("pecados secretos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("os dez mandamentos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Antropologia", "media", 14)),
    ("pais fracos deus forte", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("parabolas de jesus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("pastores e diaconos biblicos", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("pastores da igreja de deus", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("cuidando dos pobres", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("ministerio diaconal da igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("tornando se uma igreja acolhedo", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("a igreja e a surpreendente ofensa do amor de deus", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("a gloria de uma igreja verdadei", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("como jesus governa a igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("guia de trabalho das sociedades internas", Classification("05_PASTORAL", "PASTORAL", "Administracao_Eclesiastica", "alta", 18)),
    ("sociedades internas", Classification("05_PASTORAL", "PASTORAL", "Administracao_Eclesiastica", "media", 14)),
    ("educacao em casa na igreja na escola", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("basic skills for church teachers", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("planning for teaching church school", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("purpose driven youth ministry", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("purpose driven youth ministry training kit", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("christian education", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("introducing christian education", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("teaching to change lives", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("creative teaching methods", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("creative bible teaching", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("translating the good news through teaching activities", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("invitation to educational ministry", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("foundational issues in christian education", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("teaching as christian vocation", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "alta", 18)),
    ("those who can teach", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("from research to teaching", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 14)),
    ("plantando igrejas", Classification("08_MISSOES", "MISSOES", "", "media", 14)),
    ("plantar igrejas", Classification("08_MISSOES", "MISSOES", "", "media", 14)),
    ("1 & 2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("1 and 2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("1, 2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("1-2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("1 2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("1 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("2 kings", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("ruth & esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("ruth and esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("ruth esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("ezra nehemiah esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("ezra, nehemiah, esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("teaching numbers", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("teaching ruth and esther", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("numbers (jpstc)", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("numbers (brazos)", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("numbers jpstc", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("numbers brazos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 18)),
    ("leviticus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("pastoral epistles", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 peter", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("the first epistle of peter", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("teaching 1 peter", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("the letters of john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("i, ii, & iii john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1, 2, and 3 john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1, 2, 3 john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("i ii iii john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 2 3 john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("teaching 2 peter and jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("2 peter & jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("2 peter and jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("2 peter jude", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exalting jesus in john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("john - gary m. burge", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("john - gary m burge", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("john - rodney a. whitacre", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("john - rodney a whitacre", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("john gary m burge", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("john rodney a whitacre", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("an exegetical summary of john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("an exegetical summary of 1, 2, and 3 john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("an exegetical summary of 1 2 and 3 john", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exalting jesus in acts", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exalting jesus in luke", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("acts vols 1 2", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("becnt lk01", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("becnt lk02", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("a theology of luke and acts", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("a theology of mark s gospel", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("1 2 thessalonians", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 and 2 timothy titus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 2 timothy titus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 2 timothy, titus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("1 2 timothy titus", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("encountering the book of hebrews", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("exaltando jesus em 1 e 2 timote", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 18)),
    ("exalting jesus in the sermon on", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 14)),
    ("el secreto del poder de la oracion", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Oracao", "alta", 18)),
    ("el temor de dios", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Santidade", "media", 14)),
    ("escuchar la vara de dios", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("el dia del senor", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("el ultimo dia del creyente", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Escatologia", "media", 14)),
    ("un sermon para el hombre mas malo de la tierra", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("em memoria de cristo", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("a cruz e a nossa gloria", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("a infalibilidade dos propositos de deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a vitoria da fe", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("cristo crucificado", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("licao para os de pouca fe", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("um sermao para os filhinhos do senhor", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("nunca nunca nunca nunca nunca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("o leito de morte real", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Escatologia", "media", 14)),
    ("ansiedade", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("historia do cristianismo", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("historia da reforma", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 14)),
    ("christianity the first three thousand years", Classification("03_HISTORICO", "HISTORICO", "Pos_Reforma", "media", 14)),
    ("the state os theology", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("the state of theology", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("por que devemos cantar os salmo", Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "media", 14)),
    ("por que o evangelho e boa noticia", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("predestinacao para leigos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("quem trocou o meu pulpito", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("raiz e fruto", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("recomendacoes aos jovens", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 14)),
    ("robert d jones uprooting anger", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 14)),
    ("sam storms convergence spiritual journeys", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Pneumatologia", "media", 14)),
    ("samuca e seu pastor", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 14)),
    ("selecao de obras padres apologistas", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 14)),
    ("servos de deus espiritualidade", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("sinclair b ferguson um coracao voltado para deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("teologia em poesia", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("todo dever do homem", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 14)),
    ("todo o conselho de deus", Classification("01_BIBLICO", "BIBLICO", "Teologia_Biblica", "media", 14)),
    ("tolos cristaos para calvinistas e arminianos", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("tudo o que voce precisa saber sobre filosofia", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("tudo de graca", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("um deus que responde oracoes", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Oracao", "media", 14)),
    ("um discurso acerca dos pactos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Soteriologia", "media", 14)),
    ("um trabalho de amor", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("uma palavra aos mocos", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("venha jesus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("vida em comunhao", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("verdades biblicas dificeis de engolir", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
    ("governo biblico de igreja", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("ancios e diaconos biblicos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("anciaos e diaconos biblicos", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "alta", 18)),
    ("a igreja do velho testamento", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("a igreja edmund clowney", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Eclesiologia", "media", 14)),
    ("introducao as doutrinas da graca", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("pilares da graca", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 14)),
    ("crux mors inferi", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Cristologia", "media", 14)),
    ("vivendo para a gloria de deus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 14)),
    ("a mesa com jesus", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 14)),
    ("etica para viver melhor", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 14)),
]

AUTHOR_RULES = [
    ("j c ryle", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 9)),
    ("jc ryle", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 9)),
    ("j c ryle", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 9)),
    ("j r miller", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 9)),
    ("thomas watson", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("john bunyan", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("richard baxter", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("john owen", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("thomas brooks", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("richard sibbes", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("jeremiah burroughs", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("wilhelmus a brakel", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("horatius bonar", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 9)),
    ("octavius winslow", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 9)),
    ("samuel waldron", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 10)),
    ("joao calvino", Classification("04_REFORMADA", "REFORMADA", "Reformadores", "media", 10)),
    ("john calvin", Classification("04_REFORMADA", "REFORMADA", "Reformadores", "media", 10)),
    ("martinho lutero", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 10)),
    ("martin luther", Classification("03_HISTORICO", "HISTORICO", "Reforma", "media", 10)),
    ("r c sproul", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("rc sproul", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("john piper", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("joel beeke", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("martyn lloyd jones", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("jonathan edwards", Classification("04_REFORMADA", "REFORMADA", "Puritanos", "media", 10)),
    ("sinclair ferguson", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("michael horton", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 9)),
    ("timothy keller", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 8)),
    ("tim keller", Classification("04_REFORMADA", "REFORMADA", "Reformados_Contemporaneos", "media", 8)),
    ("jeffrey d johnson", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 9)),
    ("gordon h clark", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 9)),
    ("gordon h clark", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 9)),
    ("francis schaeffer", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 9)),
    ("norman l geisler", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 9)),
    ("c s lewis", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 8)),
    ("cs lewis", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 8)),
    ("joshua harris", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 8)),
    ("dave harvey", Classification("05_PASTORAL", "PASTORAL", "Lideranca", "media", 8)),
    ("nt wright", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("n t wright", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("jackie hill perry", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 8)),
    ("haddon w robinson", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 9)),
    ("jordan raynor", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Vida_Crista_Pratica", "media", 8)),
    ("m cheyne", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 8)),
    ("murray m cheyne", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Devocionais", "media", 8)),
    ("heben carlos de campos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("heber carlos de campos", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("elyse fitzpatrick", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Familia", "media", 8)),
    ("sociedade biblica do brasil", Classification("01_BIBLICO", "BIBLICO", "Introducao_Biblica", "media", 8)),
    ("hudson taylor", Classification("08_MISSOES", "MISSOES", "", "media", 10)),
    ("christopher wright", Classification("08_MISSOES", "MISSOES", "", "media", 9)),
    ("sugel michelen", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 8)),
    ("david t harvey", Classification("06_VIDA_CRISTA", "VIDA_CRISTA", "Casamento", "media", 8)),
    ("david koyzis", Classification("07_APOLOGETICA", "APOLOGETICA", "", "media", 8)),
    ("hermisten maia", Classification("02_DOUTRINARIO", "DOUTRINARIO", "Teologia_Propria", "media", 8)),
    ("rc sproul", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("r c sproul", Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "media", 8)),
    ("mauro lima", Classification("05_PASTORAL", "PASTORAL", "Discipulado", "media", 8)),
    ("eleny vassao de paula aitken", Classification("05_PASTORAL", "PASTORAL", "Aconselhamento", "media", 8)),
    ("reinaldo polito", Classification("05_PASTORAL", "PASTORAL", "Pregacao", "media", 8)),
    ("santo agostinho", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("agostinho de hipona", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("origenes", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("irineu", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("sao jeronimo", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("gregorio magno", Classification("03_HISTORICO", "HISTORICO", "Idade_Media", "media", 9)),
    ("gregorio de nissa", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("novaciano", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
    ("hilario de poitiers", Classification("03_HISTORICO", "HISTORICO", "Igreja_Primitiva", "media", 9)),
]


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")


def normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    normalized = normalized.encode("ascii", "ignore").decode("ascii")
    normalized = normalized.lower()
    normalized = re.sub(r"[^\w\s-]", " ", normalized)
    normalized = re.sub(r"[_\-]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def sanitize_filename_part(value: str, fallback: str) -> str:
    cleaned = re.sub(r"\s+", " ", value).strip(" .-_")
    cleaned = re.sub(r'[<>:"/\\|?*]', "", cleaned)
    return cleaned or fallback


def to_platform_path(path: Path) -> str:
    resolved = str(path.resolve())
    if os.name == "nt" and not resolved.startswith("\\\\?\\"):
        return f"\\\\?\\{resolved}"
    return resolved


def title_case_ptbr(value: str) -> str:
    words = []
    for index, raw_word in enumerate(value.split()):
        lower_word = raw_word.lower()
        if index > 0 and lower_word in STOPWORDS:
            words.append(lower_word)
            continue
        words.append(lower_word.capitalize())
    return " ".join(words)


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z]+", normalize_text(text))


def detect_language(text: str) -> str:
    tokens = tokenize(text)
    if not tokens:
        return "desconhecido"

    english_score = sum(1 for token in tokens if token in ENGLISH_HINTS)
    portuguese_score = sum(1 for token in tokens if token in PORTUGUESE_HINTS)

    if english_score >= 2 and english_score > portuguese_score:
        return "ingles"
    if portuguese_score >= 1 and portuguese_score >= english_score:
        return "portugues"
    return "desconhecido"


def keyword_to_pattern(keyword: str) -> re.Pattern[str]:
    normalized_keyword = normalize_text(keyword)
    escaped = re.escape(normalized_keyword)
    escaped = escaped.replace(r"\ ", r"\s+")
    return re.compile(rf"(?<!\w){escaped}(?!\w)")


def score_weighted_keywords(text: str, weighted_keywords: list[tuple[str, int]]) -> tuple[int, list[str]]:
    score = 0
    matched_keywords: list[str] = []
    for keyword, weight in weighted_keywords:
        if keyword_to_pattern(keyword).search(text):
            score += weight
            matched_keywords.append(keyword)
    return score, matched_keywords


def infer_confidence(score: int) -> str:
    if score >= 9:
        return "alta"
    if score >= 5:
        return "media"
    return "baixa"


def build_search_query(file_name: str) -> str:
    stem = Path(file_name).stem
    stem = re.sub(r"[_\-]+", " ", stem)
    stem = re.sub(r"\s+", " ", stem).strip()
    return stem


def fetch_url_text(url: str, timeout_seconds: int = 8) -> str:
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0 Safari/537.36"
            )
        },
    )
    with urlopen(request, timeout=timeout_seconds) as response:
        content = response.read().decode("utf-8", errors="ignore")
    return html.unescape(content)


def extract_search_snippets(raw_html: str) -> list[str]:
    snippets = re.findall(r">(.*?)<", raw_html, flags=re.DOTALL)
    cleaned_snippets = []
    for snippet in snippets:
        cleaned = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", snippet)).strip()
        if len(cleaned) >= 20:
            cleaned_snippets.append(cleaned)
    return cleaned_snippets[:40]


def classify_from_text(text: str) -> Classification:
    return classify_book(text)


def research_book(file_name: str) -> ResearchResult | None:
    query = build_search_query(file_name)

    for source_name, url_template in RESEARCH_SOURCES:
        url = url_template.format(query=quote_plus(query))
        try:
            LOGGER.info("Pesquisando na web: %s", url)
            raw_html = fetch_url_text(url)
        except Exception as exc:
            LOGGER.warning("Falha ao pesquisar em %s: %s", source_name, exc)
            continue

        for snippet in extract_search_snippets(raw_html):
            classification = classify_from_text(snippet)
            if classification.area_code != "99_A_CLASSIFICAR" and classification.score >= 6:
                return ResearchResult(
                    classification=classification,
                    source_name=source_name,
                    source_url=url,
                    query=query,
                )

    return None


def looks_like_author_name(segment: str) -> bool:
    normalized = normalize_text(segment)
    if not normalized or any(char.isdigit() for char in normalized):
        return False

    words = normalized.split()
    if not 1 <= len(words) <= 5:
        return False

    if any(word in NON_AUTHOR_HINTS for word in words):
        return False

    if segment_has_title_signal(segment):
        return False

    alpha_like = sum(1 for word in words if re.fullmatch(r"[a-z]+", word))
    return alpha_like >= max(1, len(words) - 1)


def apply_special_title_rules(file_name: str) -> Classification | None:
    normalized_name = normalize_text(Path(file_name).stem)
    for marker, classification in SPECIAL_TITLE_RULES:
        if marker in normalized_name:
            return classification
    return None


def apply_author_rules(file_name: str) -> Classification | None:
    normalized_name = normalize_text(Path(file_name).stem)
    for marker, classification in AUTHOR_RULES:
        if marker in normalized_name:
            return classification
    return None


def find_marker_position(text: str, markers: set[str]) -> int | None:
    positions: list[int] = []
    for marker in markers:
        match = re.search(rf"(?<![a-z0-9]){re.escape(marker)}(?![a-z0-9])", text)
        if match is not None:
            positions.append(match.start())
    if not positions:
        return None
    return min(positions)


def detect_commentary_classification(file_name: str) -> Classification | None:
    normalized_name = normalize_text(Path(file_name).stem)

    if any(marker in normalized_name for marker in COMMENTARY_EXCLUSION_MARKERS):
        return None

    has_commentary_signal = any(marker in normalized_name for marker in COMMENTARY_SERIES_MARKERS)
    if not has_commentary_signal:
        return None

    old_testament_position = find_marker_position(normalized_name, OLD_TESTAMENT_BOOK_MARKERS)
    new_testament_position = find_marker_position(normalized_name, NEW_TESTAMENT_BOOK_MARKERS)

    if old_testament_position is None and new_testament_position is None:
        return None

    if old_testament_position is not None and (
        new_testament_position is None or old_testament_position < new_testament_position
    ):
        return Classification("01_BIBLICO", "BIBLICO", "Comentarios_AT", "alta", 17)

    if new_testament_position is not None:
        return Classification("01_BIBLICO", "BIBLICO", "Comentarios_NT", "alta", 17)

    return None


def classify_book(file_name: str) -> Classification:
    special_match = apply_special_title_rules(file_name)
    if special_match is not None:
        return special_match

    commentary_match = detect_commentary_classification(file_name)
    if commentary_match is not None:
        return commentary_match

    author_match = apply_author_rules(file_name)
    if author_match is not None:
        return author_match

    normalized_name = normalize_text(file_name)
    best_match: Classification | None = None
    best_score = 0
    second_best_score = 0

    for area_code, rule in CATEGORY_RULES.items():
        area_score, _ = score_weighted_keywords(normalized_name, rule["area_keywords"])
        subfolder_score = 0
        best_subfolder = ""

        for subfolder_name, keywords in rule["subfolders"].items():
            current_score, _ = score_weighted_keywords(normalized_name, keywords)
            if current_score > subfolder_score:
                subfolder_score = current_score
                best_subfolder = subfolder_name

        total_score = area_score + subfolder_score
        if total_score > second_best_score:
            if total_score > best_score:
                second_best_score = best_score
            else:
                second_best_score = total_score

        if total_score > best_score:
            best_score = total_score
            best_match = Classification(
                area_code=area_code,
                area_label=rule["label"],
                subfolder=best_subfolder,
                confidence=infer_confidence(total_score),
                score=total_score,
            )

    if best_match is None or best_score < 5:
        return Classification(
            area_code="99_A_CLASSIFICAR",
            area_label="A_CLASSIFICAR",
            subfolder="",
            confidence="baixa",
            score=best_score,
        )

    if best_score - second_best_score < 2:
        return Classification(
            area_code="99_A_CLASSIFICAR",
            area_label="A_CLASSIFICAR",
            subfolder="",
            confidence="baixa",
            score=best_score,
        )

    if best_match.subfolder == "":
        area_has_subfolders = bool(CATEGORY_RULES[best_match.area_code]["subfolders"])
        minimum_root_score = 7 if area_has_subfolders else 6
        if best_score < minimum_root_score:
            return Classification(
                area_code="99_A_CLASSIFICAR",
                area_label="A_CLASSIFICAR",
                subfolder="",
                confidence="baixa",
                score=best_score,
            )

        return Classification(
            area_code=best_match.area_code,
            area_label=best_match.area_label,
            subfolder=best_match.subfolder,
            confidence=best_match.confidence,
            score=best_match.score,
        )

    return best_match


def build_context_text(source_file: Path, source_dir: Path) -> str:
    try:
        relative_parent = source_file.parent.relative_to(source_dir)
    except ValueError:
        relative_parent = source_file.parent

    parts = [part for part in relative_parent.parts if part not in {".", ""}]
    return " ".join(parts)


def classify_with_context(file_name: str, context_text: str) -> Classification:
    direct_match = classify_book(file_name)
    if context_text.strip() == "":
        return direct_match

    if direct_match.area_code != "99_A_CLASSIFICAR" and direct_match.score >= 9:
        return direct_match

    contextual_match = classify_book(f"{context_text} {file_name}")
    if contextual_match.area_code == "99_A_CLASSIFICAR":
        return direct_match

    if direct_match.area_code == "99_A_CLASSIFICAR":
        return contextual_match

    if contextual_match.score >= direct_match.score + 2:
        return contextual_match

    return direct_match


def segment_has_title_signal(segment: str) -> bool:
    normalized_segment = normalize_text(segment)
    for rule in CATEGORY_RULES.values():
        if score_weighted_keywords(normalized_segment, rule["area_keywords"])[0] > 0:
            return True
        for keywords in rule["subfolders"].values():
            if score_weighted_keywords(normalized_segment, keywords)[0] > 0:
                return True
    return False


def parse_existing_catalog_name(file_stem: str) -> tuple[str, str] | None:
    match = re.match(
        r"^\[(?P<area>[^\]]+)\]\s+(?P<author>.+?)\s+-\s+(?P<title>.+?)\s+\((?P<subtheme>[^()]*)\)\s*$",
        file_stem.strip(),
    )
    if match is None:
        return None

    author = match.group("author").strip()
    title = match.group("title").strip()
    if not author or not title:
        return None

    return author, title


def strip_existing_catalog_metadata(file_stem: str) -> str:
    cleaned = re.sub(r"^\[[^\]]+\]\s*", "", file_stem).strip()
    cleaned = re.sub(r"^Autor Desconhecido\s+-\s+", "", cleaned, flags=re.IGNORECASE)
    trailing_match = re.search(r"\(([^()]*)\)\s*$", cleaned)
    if trailing_match:
        trailing_value = trailing_match.group(1).strip()
        if trailing_value in KNOWN_SUBTHEMES:
            cleaned = cleaned[: trailing_match.start()].rstrip()
    return cleaned


def infer_author_and_title(file_stem: str) -> tuple[str, str]:
    existing_catalog = parse_existing_catalog_name(file_stem)
    if existing_catalog is not None:
        author, title = existing_catalog
        return (
            sanitize_filename_part(title_case_ptbr(author), "Autor Desconhecido"),
            sanitize_filename_part(title_case_ptbr(title), "Titulo Sem Identificacao"),
        )

    cleaned = strip_existing_catalog_metadata(file_stem)
    cleaned = re.sub(r"[_]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -_")
    parts = [part.strip() for part in re.split(r"\s-\s", cleaned) if part.strip()]

    if " -- " in cleaned:
        pieces = [piece.strip(" -_") for piece in cleaned.split(" -- ") if piece.strip(" -_")]
        if len(pieces) >= 2:
            cleaned = f"{pieces[0]} - {pieces[1]}"
            parts = [piece.strip() for piece in cleaned.split(" - ") if piece.strip()]

    if len(parts) >= 2:
        possible_author = parts[-1]
        possible_title = " - ".join(parts[:-1])

        if len(parts) == 2:
            left = parts[0]
            right = parts[1]
            left_has_title_signal = segment_has_title_signal(left)
            right_has_title_signal = segment_has_title_signal(right)
            left_looks_author = looks_like_author_name(left)
            right_looks_author = looks_like_author_name(right)

            if left_has_title_signal and not right_has_title_signal:
                author = right
                title = left
            elif right_has_title_signal and not left_has_title_signal:
                author = left
                title = right
            elif right_looks_author and not left_looks_author:
                author = right
                title = left
            elif left_looks_author and not right_looks_author:
                author = left
                title = right
            else:
                author = "Autor Desconhecido"
                title = cleaned
        else:
            if looks_like_author_name(possible_author):
                author = possible_author
                title = possible_title
            else:
                author = "Autor Desconhecido"
                title = cleaned
    else:
        author = "Autor Desconhecido"
        title = cleaned

    author = title_case_ptbr(author)
    title = title_case_ptbr(title)
    return (
        sanitize_filename_part(author, "Autor Desconhecido"),
        sanitize_filename_part(title, "Titulo Sem Identificacao"),
    )


def build_new_name(source_file: Path, classification: Classification) -> str:
    author, title = infer_author_and_title(source_file.stem)
    subtheme = classification.subfolder or "Geral"
    extension = source_file.suffix.lower() or ".pdf"
    return f"[{classification.area_label}] {author} - {title} ({subtheme}){extension}"


def report_subfolder_label(classification: Classification) -> str:
    if classification.area_code == "99_A_CLASSIFICAR":
        return "99_A_CLASSIFICAR"
    return classification.subfolder or "RAIZ_AREA"


def collect_supported_files(source_dir: Path) -> list[Path]:
    files: list[Path] = []
    for path in source_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(path)
    return sorted(files)


def is_inside_canonical_root(path: Path, source_dir: Path) -> bool:
    try:
        relative_path = path.relative_to(source_dir)
    except ValueError:
        return False

    if not relative_path.parts:
        return False
    return relative_path.parts[0] in CANONICAL_ROOTS


def filter_candidate_files(source_dir: Path, scope_mode: str) -> list[Path]:
    all_files = collect_supported_files(source_dir)

    if scope_mode == "all_recursive":
        return all_files

    if scope_mode == "outside_canonical":
        return [path for path in all_files if not is_inside_canonical_root(path, source_dir)]

    return all_files


def ensure_structure(target_root: Path) -> None:
    target_root.mkdir(parents=True, exist_ok=True)
    (target_root / "99_A_CLASSIFICAR").mkdir(parents=True, exist_ok=True)
    (target_root / "09_IDIOMAS" / "English" / "99_A_CLASSIFICAR").mkdir(parents=True, exist_ok=True)

    for area_code, rule in CATEGORY_RULES.items():
        area_folder = target_root / area_code
        area_folder.mkdir(parents=True, exist_ok=True)
        for subfolder_name in rule["subfolders"]:
            (area_folder / subfolder_name).mkdir(parents=True, exist_ok=True)

        english_area_folder = target_root / "09_IDIOMAS" / "English" / area_code
        english_area_folder.mkdir(parents=True, exist_ok=True)
        for subfolder_name in rule["subfolders"]:
            (english_area_folder / subfolder_name).mkdir(parents=True, exist_ok=True)


def resolve_destination(target_root: Path, classification: Classification, language: str) -> Path:
    if language == "ingles":
        english_root = target_root / "09_IDIOMAS" / "English"
        if classification.area_code == "99_A_CLASSIFICAR":
            return english_root / "99_A_CLASSIFICAR"

        destination = english_root / classification.area_code
        if classification.subfolder:
            destination = destination / classification.subfolder
        return destination

    if classification.area_code == "99_A_CLASSIFICAR":
        return target_root / "99_A_CLASSIFICAR"

    destination = target_root / classification.area_code
    if classification.subfolder:
        destination = destination / classification.subfolder
    return destination


def unique_destination(destination_dir: Path, desired_name: str, current_path: Path | None = None) -> Path:
    target_path = destination_dir / desired_name
    counter = 1
    while target_path.exists():
        if current_path is not None and target_path.resolve() == current_path.resolve():
            return target_path
        target_path = destination_dir / f"{target_path.stem} ({counter}){target_path.suffix}"
        counter += 1
    return target_path


def write_report(report_path: Path, rows: list[dict[str, str]]) -> None:
    """Write report as Excel file with filtering and formatting."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    
    fieldnames = [
        "nome_original",
        "novo_nome",
        "extensao",
        "area",
        "subpasta",
        "idioma",
        "fonte_pesquisa",
        "caminho_final",
        "status",
    ]
    
    # Change extension from .csv to .xlsx
    xlsx_path = report_path.with_suffix('.xlsx')
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Relatório"
    
    # Write headers with formatting
    header_fill = PatternFill(start_color="143642", end_color="143642", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    for col_num, fieldname in enumerate(fieldnames, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = fieldname
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    # Write data
    for row_num, row in enumerate(rows, 2):
        for col_num, fieldname in enumerate(fieldnames, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = row.get(fieldname, "")
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    
    # Set column widths
    column_widths = {
        "nome_original": 25,
        "novo_nome": 30,
        "extensao": 10,
        "area": 15,
        "subpasta": 20,
        "idioma": 12,
        "fonte_pesquisa": 20,
        "caminho_final": 35,
        "status": 15,
    }
    
    for col_num, fieldname in enumerate(fieldnames, 1):
        ws.column_dimensions[get_column_letter(col_num)].width = column_widths.get(fieldname, 15)
    
    # Add autofilter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(fieldnames))}{len(rows) + 1}"
    
    # Save workbook
    wb.save(xlsx_path)
    LOGGER.info("Relatório salvo em %s", xlsx_path)
    
    # Keep original report_path for compatibility (it will be .xlsx now)
    report_path = xlsx_path


def process_files(
    source_dir: Path,
    target_root: Path,
    dry_run: bool,
    research_enabled: bool,
    scope_mode: str,
) -> Path:
    ensure_structure(target_root)

    report_rows: list[dict[str, str]] = []
    candidate_files = filter_candidate_files(source_dir, scope_mode)
    LOGGER.info("Encontrados %s arquivos suportados em %s", len(candidate_files), source_dir)

    for source_file in candidate_files:
        language = detect_language(source_file.stem)
        context_text = build_context_text(source_file, source_dir)
        classification = classify_with_context(source_file.name, context_text)
        research_result: ResearchResult | None = None

        if research_enabled and classification.area_code == "99_A_CLASSIFICAR":
            research_result = research_book(f"{source_file.name} {context_text}".strip())
            if research_result is not None:
                classification = research_result.classification

        new_name = build_new_name(source_file, classification)
        destination_dir = resolve_destination(target_root, classification, language)
        final_path = unique_destination(destination_dir, new_name, current_path=source_file)
        same_location = source_file.resolve() == final_path.resolve()
        status = "SIMULADO" if dry_run else "MOVIDO"
        if same_location:
            status = "MANTIDO" if not dry_run else "SIMULADO_MANTIDO"

        if classification.area_code == "99_A_CLASSIFICAR":
            status = f"{status}_DUVIDA"

        LOGGER.info(
            "[%s|score=%s|idioma=%s] %s -> %s",
            classification.confidence.upper(),
            classification.score,
            language.upper(),
            source_file.name,
            final_path,
        )

        if not dry_run and not same_location:
            destination_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(to_platform_path(source_file), to_platform_path(final_path))

        report_rows.append(
            {
                "nome_original": str(source_file.relative_to(source_dir)),
                "novo_nome": final_path.name,
                "extensao": source_file.suffix.lower(),
                "area": classification.area_code,
                "subpasta": report_subfolder_label(classification),
                "idioma": language,
                "fonte_pesquisa": (
                    f"{research_result.source_name} | {research_result.source_url}"
                    if research_result is not None
                    else ""
                ),
                "caminho_final": str(final_path),
                "status": status,
            }
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = target_root / f"relatorio_organizacao_{timestamp}.xlsx"
    write_report(report_path, report_rows)
    LOGGER.info("Relatorio salvo em %s", report_path)
    return report_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Organiza livros teologicos em pastas com base no nome do arquivo."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("99_A_CLASSIFICAR"),
        help="Pasta de origem com os PDFs a classificar.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=Path("TEOLOGIA"),
        help="Pasta raiz onde os livros serao organizados.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Executa em modo de teste sem mover arquivos.",
    )
    parser.add_argument(
        "--research",
        action="store_true",
        help="Quando necessario, consulta a web para tentar classificar titulos ambiguos.",
    )
    parser.add_argument(
        "--scope-mode",
        choices=["outside_canonical", "all_recursive"],
        default="outside_canonical",
        help=(
            "Define o escopo do processamento quando a origem e a propria biblioteca: "
            "'outside_canonical' processa apenas arquivos fora de 01_..09_/99_; "
            "'all_recursive' reprocessa toda a arvore."
        ),
    )
    return parser


def main() -> int:
    configure_logging()
    parser = build_parser()
    args = parser.parse_args()

    source_dir = args.source.resolve()
    target_root = args.target.resolve()

    if not source_dir.exists():
        LOGGER.error("A pasta de origem nao existe: %s", source_dir)
        return 1

    if not source_dir.is_dir():
        LOGGER.error("O caminho de origem nao e uma pasta: %s", source_dir)
        return 1

    LOGGER.info("Modo dry-run: %s", "ATIVADO" if args.dry_run else "DESATIVADO")
    LOGGER.info("Pesquisa web: %s", "ATIVADA" if args.research else "DESATIVADA")
    LOGGER.info("Escopo: %s", args.scope_mode)
    process_files(
        source_dir=source_dir,
        target_root=target_root,
        dry_run=args.dry_run,
        research_enabled=args.research,
        scope_mode=args.scope_mode,
    )
    LOGGER.info("Processo concluido.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
