"""Build a local, reversible source/lesson index. Run --check after editing lesson HTML."""
from collections import Counter
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
PORT = ROOT / 'portfolio'
read = lambda path: path.read_text(encoding='utf-8')
doc = lambda path: json.loads(read(path))
visible = lambda s: ' '.join(unescape(re.sub(r'<[^>]+>', ' ', s)).split())


def inventory():
    def ids(file, key, minimum):
        items = doc(PORT / f'islamglobal-{file}.json')[key]
        keys = {v['id'] for v in items}
        assert len(keys) == len(items) >= minimum, key
        return keys
    base = ids('requirement-crosswalk', 'operational', 100)
    features = ids('2027-features', 'features', 105)
    ids('2027-features', 'centers', 15)
    ids('expansion-30', 'areas', 30)
    ids('requirement-crosswalk', 'refinements', 11)
    for row in doc(PORT / 'islamglobal-requirement-crosswalk.json')['refinements']:
        assert set(row['operational']) <= base and set(row['features']) <= features, row['id']
    data = doc(PORT / 'islamglobal-topic-locale-index.json')
    assert len(set(data['locale_tags'])) == len(data['locale_tags']) >= 181
    assert len({x['id'] for x in data['topics']}) == len(data['topics']) >= 418
    return data['topics']


CASES = {
    "https://iifa-aifi.org/en/1698.html": "cases:organ",
    "https://iifa-aifi.org/en/1661.html": "cases:ivf",
    "https://iifa-aifi.org/en/33637.html": "cases:urgent",
    "https://iifa-aifi.org/en/1789.html": "cases:work",
    "https://www.dar-alifta.org/en/fatwa/details/22363/acquiring-the-citizenship-of-a-non-muslim-country": "cases:minority",
    "https://diykapi.diyanet.gov.tr/api/Files/ReadFile/0193c42d-d187-7b28-5d62-d6f9e37013e7#page=53": "cases:online",
    "https://iifa-aifi.org/en/33403.html": "cases:deposits",
    "https://www.kvkk.gov.tr/SharedFolderServer/CMSFiles/14a17049-71da-4417-a07b-961f75a0070e.PDF#page=26": "cases:kvkk",
    "https://iifa-aifi.org/en/33591.html": "cases:ifta"
}

LIFE = {
    "https://www.who.int/publications/i/item/9789240045989": "life:newborn",
    "https://cdn.who.int/media/docs/default-source/mca-documents/child/early-child-development/executive-summary-guideline-improving-early-childhood-development.pdf#page=5": "life:early",
    "https://www.who.int/initiatives/global-accelerated-action-for-the-health-of-adolescent/aa-ha%21-guidance-2d-edition/chapter-5/section-5-2": "life:young",
    "https://www.who.int/news-room/questions-and-answers/item/ageing-ageism": "life:ageism",
    "https://cdn.who.int/media/docs/default-source/mca-documents/ageing/icope-training-programme/module-15/who-icope_m15_caregiver-support_fg.pdf#page=15": "life:care",
    "https://www.nhs.uk/nhs-services/gps/what-to-ask-your-doctor/": "life:doctor",
    "https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/feelings-and-symptoms/grief-bereavement-loss/": "life:grief",
    "https://www.who.int/tools/your-life-your-health/life-phase/later-adulthood/being-social-in-later-adulthood": "life:social"
}

DIGITAL = {
    "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=10": "digital:ai",
    "https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Web_standards/How_the_web_works": "digital:net",
    "https://www.cisa.gov/sites/default/files/2024-09/Secure-Our-World-4-Easy-Ways-Stay-Safe-Online-Tip-Sheet.pdf#page=1": "digital:sec",
    "https://csrc.nist.gov/pubs/ir/8202/final": "digital:chain",
    "https://www.ftc.gov/news-events/news/press-releases/2021/10/ftc-ramp-enforcement-against-illegal-dark-patterns-trick-or-trap-consumers-subscriptions": "digital:sale",
    "https://www.who.int/news-room/questions-and-answers/item/addictive-behaviours-gaming-disorder": "digital:game",
    "https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/principles-gdpr_en": "digital:priv",
    "https://www.unesco.org/ethics-ai/en/recommendation": "digital:ethai",
    "https://plato.stanford.edu/entries/epistemology/": "digital:know",
    "https://plato.stanford.edu/entries/ethics-virtue/": "digital:eth",
    "https://plato.stanford.edu/archives/spr2024/entries/logic-ontology/index.html": "digital:being",
    "https://plato.stanford.edu/archives/spr2024/entries/fallacies/": "digital:fall",
    "https://plato.stanford.edu/entries/arabic-islamic-metaphysics/": "digital:isl",
    "https://plato.stanford.edu/entries/testimony-episprob/": "digital:testimony",
    "https://www.unesco.org/sites/default/files/f._jfnd_handbook_module_2.pdf#page=1": "digital:news",
    "https://encyclopedia.ushmm.org/content/en/article/nazi-propaganda-and-censorship": "digital:prop",
    "https://cor.inquirygroup.org/curriculum/lessons/intro-to-lateral-reading/": "digital:lateral"
}

SCIENCE = {
    "https://science.nasa.gov/universe/overview/": "science:nas1",
    "https://science.nasa.gov/universe/stars/": "science:nas2",
    "https://science.nasa.gov/helio-and-you-seasons-on-earth-mars-and-beyond/": "science:nas3",
    "https://science.nasa.gov/solar-system/planets/": "science:nas4",
    "https://science.nasa.gov/universe/galaxies/": "science:nas5",
    "https://science.nasa.gov/svs/the-andromeda-galaxy/": "science:light",
    "https://science.nasa.gov/solar-system/10-things-einstein-got-right/": "science:rel",
    "https://plato.stanford.edu/entries/scientific-method/": "science:method",
    "https://plato.stanford.edu/entries/metaphysics/": "science:met",
    "https://www.abs.gov.au/statistics/understanding-statistics/statistical-terms-and-concepts/correlation-and-causation": "science:stats",
    "https://catalogofbias.org/biases/confirmation-bias/": "science:bias",
    "https://www.cochrane.org/evidence/what-are-systematic-reviews": "science:evid",
    "https://plato.stanford.edu/entries/logic-classical/": "science:formal",
    "https://www.acs.org/content/dam/acsorg/education/k-8/inquiry-in-action/fifth-grade/g5-l4.1-bkgd.pdf#page=1": "science:chem",
    "https://openstax.org/books/prealgebra-2e/pages/6-2-solve-general-applications-of-percent": "science:math",
    "https://openstax.org/books/physics/pages/2-key-equations": "science:phys",
    "https://openstax.org/books/biology-2e/pages/8-1-overview-of-photosynthesis": "science:biology",
    "https://assets.science.nasa.gov/content/dam/science/psd/solar/2023/09/v/voyagescalemodelss.pdf#page=15": "science:sciMod",
    "https://imagine.gsfc.nasa.gov/features/yba/M31_velocity/lightcurve/more.html": "science:lightlaw"
}

FIELDS = {
    "https://rpl.hds.harvard.edu/resource/core-principles": "field:harv",
    "https://www.sefaria.org/Deuteronomy.6.4": "field:torah",
    "https://www.vatican.va/archive/ENG0015/__P17.HTM": "field:church",
    "https://www.dhammatalks.org/suttas/SN/SN56_11.html": "field:sutta",
    "https://plato.stanford.edu/entries/atheism-agnosticism/": "field:atheist",
    "https://www.cbd.int/convention/articles/default.shtml?a=cbd-02": "field:bio",
    "https://www.usgs.gov/special-topics/water-science-school/science/water-cycle": "field:water",
    "https://www.genome.gov/genetics-glossary/Gene": "field:gene",
    "https://www.woah.org/en/what-we-do/animal-health-and-welfare/animal-welfare/": "field:animal",
    "https://www.fao.org/pollination/en/": "field:bee",
    "https://openknowledge.fao.org/3/i5199e/i5199e.pdf#page=64": "field:soil",
    "https://science.nasa.gov/climate-change/faq/whats-the-difference-between-weather-and-climate/": "field:climate"
}

LAW = {
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6098.pdf": "law:tbk",
    "https://mevzuat.gov.tr/mevzuatmetin/1.5.4721.htm": "law:tmk",
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6325.pdf": "law:arabul",
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.2709.pdf": "law:anayasa",
    "https://aile.gov.tr/media/12073/engellilerin_haklarina_iliskin_sozlesme.pdf#page=6": "law:eris",
    "https://www.w3.org/TR/WCAG22/": "law:klavye",
    "https://india.un.org/sites/default/files/2023-11/UDHR%202017%20text%20English_print%20%281%29.pdf#page=11": "law:bildirge"
}

STUDY = {
    "https://educationendowmentfoundation.org.uk/education-evidence/teaching-learning-toolkit/metacognition-and-self-regulation": "study:self",
    "https://cor.inquirygroup.org/blog/lateral-reading-current-events/": "study:crit",
    "https://www.coe.int/en/web/common-european-framework-reference-languages/table-2-cefr-3.3-common-reference-levels-self-assessment-grid": "study:lang",
    "https://learnenglish.britishcouncil.org/english-levels/improve-your-english-level/five-tips-busy-learners-listening-speaking": "study:lang2",
    "https://www.uil.unesco.org/en/unesco-institute/mandate/lifelong-learning": "study:life",
    "https://www.open.edu/openlearn/mod/oucontent/view.php?id=8553&section=1.1": "study:choice",
    "https://www.learningscientists.org/blog/2016/6/23-1": "study:recall",
    "https://learningcenter.unc.edu/tips-and-tools/using-planners/": "study:time",
    "https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ejsp.674": "study:habit2",
    "https://cancercontrol.cancer.gov/sites/default/files/2020-06/goal_intent_attain.pdf#page=1": "study:goals",
    "https://www.ilo.org/resource/ilos-2016-general-principles-and-operational-guidelines-fair-recruitment": "study:wages2",
    "https://www.investor.gov/introduction-investing/investing-basics/what-risk": "study:risk",
    "https://www.investor.gov/introduction-investing/getting-started/understanding-fees": "study:fees",
    "https://www.investor.gov/protect-your-investments/fraud/protect-your-money": "study:fund",
    "https://www.sc.com.my/development/icm/shariah-compliant-securities": "study:sharia",
    "https://iifa-aifi.org/en/33163.html": "study:coins",
    "https://www.sc.com.my/api/documentms/download.ashx?id=19e924bb-3d3f-405f-9fc2-0008f02fdd2a#page=4": "study:coins2",
    "https://iifa-aifi.org/en/54164.html": "study:debt",
    "https://iifa-aifi.org/en/32844.html": "study:profit",
    "https://iifa-aifi.org/en/32332.html": "study:mur"
}

DOCUMENTS = {
    "https://iifa-aifi.org/en/33421.html": "record:iifa",
    "https://iifa-aifi.org/en/56077.html": "record:iifa2",
    "https://www.muis.gov.sg/halal/for-consumers/": "record:muis",
    "https://halal.muis.gov.sg/verify": "record:validate"
}

LEARNING = {
    "https://www.nhlbi.nih.gov/health/heart": "education:hx",
    "https://www.nhlbi.nih.gov/health/heart/blood-flow": "education:flow",
    "https://www.nhlbi.nih.gov/health/lungs": "education:lung",
    "https://www.nhlbi.nih.gov/health/lungs/breathing-benefits": "education:resp",
    "https://www.cdc.gov/sleep/about/index.html": "education:sleep",
    "https://www.nhlbi.nih.gov/health/sleep-deprivation/healthy-sleep-habits": "education:sleep2",
    "https://www.who.int/news-room/fact-sheets/detail/physical-activity": "education:activity",
    "https://www.cdc.gov/physical-activity-basics/adding-adults/index.html": "education:move",
    "https://www.who.int/news-room/feature-stories/detail/how-do-vaccines-work": "education:immune",
    "https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-what-is-vaccination": "education:vac",
    "https://www.who.int/europe/publications/i/item/9789289054782": "education:screen",
    "https://www.cdc.gov/chronic-disease/prevention/index.html": "education:prevention",
    "https://www.redcross.org/take-a-class/first-aid/performing-first-aid/first-aid-steps": "education:aid",
    "https://www.resus.org.uk/professional-library/2025-resuscitation-guidelines/adult-basic-life-support-guidelines": "education:ems",
    "https://www.who.int/news-room/fact-sheets/detail/noncommunicable-diseases": "education:chronic",
    "https://www.who.int/publications/i/item/WHO-HIS-SDS-2019.4": "education:prescribe",
    "https://www.who.int/initiatives/medication-without-harm": "education:meds",
    "https://www.who.int/news-room/fact-sheets/detail/disability-and-health": "education:access",
    "https://www.ada.gov/resources/effective-communication/": "education:awards",
    "https://www.who.int/publications/i/item/9789240093249": "education:patient",
    "https://www.nhs.uk/tests-and-treatments/consent-to-treatment/": "education:consent",
    "https://www.who.int/news-room/fact-sheets/detail/ageing-and-health": "education:age",
    "https://www.who.int/news-room/questions-and-answers/item/healthy-ageing-and-functional-ability": "education:healthy",
    "https://www.who.int/news-room/fact-sheets/detail/healthy-diet": "education:food",
    "https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label": "education:labels",
    "https://www.who.int/publications/i/item/9789241594639": "education:safe",
    "https://www.who.int/news-room/fact-sheets/detail/food-safety": "education:food2",
    "https://www.who.int/news-room/fact-sheets/detail/food-additives": "education:add",
    "https://www.efsa.europa.eu/en/topics/topic/food-additives": "education:addf",
    "https://www.who.int/news-room/fact-sheets/detail/alcohol": "education:alcohol",
    "https://www.fao.org/newsroom/story/15-quick-tips-for-reducing-food-waste-and-becoming-a-Food-hero/en": "education:tips",
    "https://medlineplus.gov/evaluatinghealthinformation.html": "education:healthinfo"
,
    "https://www.unicef.org/child-rights-convention/convention-text": "education:rights",
    "https://www.unicef.org/asia-pacific/blog/power-playful-parenting": "education:play",
    "https://www.unicef.org/parenting/child-care/keep-your-child-safe-online": "education:online",
    "https://www.nspcc.org.uk/media/pilh5ucp/pants-parents-guide.pdf#page=7": "education:pants",
    "https://learning.nspcc.org.uk/research-resources/2019/let-children-know-you-re-listening": "education:listen",
    "https://www.nhs.uk/conditions/early-or-delayed-puberty/": "education:puberty",
    "https://www.nimh.nih.gov/health/publications/the-teen-brain-7-things-to-know": "education:teen",
    "https://www.nichd.nih.gov/health/topics/neuro/conditioninfo/parts": "education:nerves",
    "https://developingchild.harvard.edu/wp-content/uploads/2024/10/Enhancing-and-Practicing-Executive-Function-Skills-with-Children-from-Infancy-to-Adolescence-1.pdf#page=2": "education:focus",
    "https://ies.ed.gov/ncee/WWC/PracticeGuide/1/Published": "education:memory",
    "https://www.nimh.nih.gov/health/topics/caring-for-your-mental-health": "education:care",
    "https://www.who.int/news-room/fact-sheets/detail/adolescent-mental-health": "education:adolescent",
    "https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/self-help-cbt-techniques/reframing-unhelpful-thoughts/": "education:reframe",
    "https://www.nimh.nih.gov/health/topics/obsessive-compulsive-disorder-ocd": "education:ocd",
    "https://www.nimh.nih.gov/health/publications/obsessive-compulsive-disorder-when-unwanted-thoughts-or-repetitive-behaviors-take-over": "education:ocdguide",
    "https://www.who.int/news-room/fact-sheets/detail/anxiety-disorders": "education:anxiety",
    "https://www.who.int/news-room/questions-and-answers/item/stress": "education:stress",
    "https://www.who.int/news-room/fact-sheets/detail/depression": "education:depression",
    "https://www.nimh.nih.gov/health/publications/teen-depression": "education:teendep",
    "https://www.who.int/news-room/questions-and-answers/item/suicide": "education:urgent",
    "https://www.apa.org/topics/resilience/building-your-resilience": "education:resilience",
    "https://www.nimh.nih.gov/health/topics/psychotherapies": "education:therapy"
}

GUIDES = {
    "https://www.who.int/news-room/commentaries/detail/health-workers-listening-when-women-need-it-most": "guide:who-health",
    "https://www.unodc.org/e4j/ar/crime-prevention-criminal-justice/module-3/key-issues/3--key-components-of-the-right-of-access-to-legal-aid.html": "guide:un-legal",
    "https://carecouragechange.euro.who.int/lives": "guide:who-support"
}

KINDS = {'dergipark.org.tr':'Makale', 'hacumre.diyanet.gov.tr':'Diyanet', 'www.moh.gov.sa':'Suudi Arabistan Sağlık Bakanlığı',
         'quran.com': 'Ayet ve sûre', 'sunnah.com': 'Hadis',
         'islamansiklopedisi.org.tr': 'TDV', 'namaz.diyanet.gov.tr': 'Diyanet',
         'dijital.diyanet.gov.tr': 'Diyanet', 'kuran.diyanet.gov.tr': 'Diyanet',
         'www.deadseascrolls.org.il': 'Yazma eser', 'www.codexsinaiticus.org': 'Yazma eser'}


# Attributed catalogue notes for the specific linked records. Not local approvals.
GRADING = {
    'hadith:abudawud:61': [['Elbânî','Hasen sahih']],
    'hadith:abudawud:2201': [['Elbânî','Sahih']],
    'hadith:tirmidhi:1647': [['Tirmizî','Hasen sahih'],['Dârüsselâm','Sahih']],
    'hadith:tirmidhi:1987': [['Dârüsselâm','Hasen']],
    'hadith:nasai:75': [['Dârüsselâm','Sahih']],
    'hadith:ibnmajah:224': [['Dârüsselâm','Bu isnad çok zayıf. İlk cümleye ilişkin notu ayrıca okuyun.']],
    'hadith:ibnmajah:4227': [['Dârüsselâm','Sahih']],
    'hadith:ahmad:168': [['Dârüsselâm','Sahih']],
}


TAFSIR_EDITIONS = {'16': 'ar-muyassar', '91': 'ar-saadi'}


def tafsir_key(parts):
    # The edition and passage both belong in the key. Never infer an edition from a title.
    match = re.fullmatch(r'/([1-9][0-9]{0,2}):([1-9][0-9]{0,2})/tafsirs/([1-9][0-9]*)', parts.path)
    if (parts.scheme != 'https' or parts.netloc != 'quran.com' or not match
            or parts.query or parts.fragment or match[3] not in TAFSIR_EDITIONS):
        raise ValueError('Unknown commentary locator')
    return f'tafsir:{match[3]}:{match[1]}:{match[2]}'


def hadith_key(path):
    regular = re.fullmatch(r'/(bukhari|muslim|tirmidhi|ibnmajah|abudawud|nasai|ahmad):([1-9]\d*[a-z]?)', path)
    if regular:
        return 'hadith:' + ':'.join(regular.groups())
    # The Muwatta uses book and report numbers, not a global number.
    local = re.fullmatch(r'/malik/([1-9]\d*)/([1-9]\d*)', path)
    if local:
        return 'hadith:malik:' + '/'.join(local.groups())
    raise ValueError('Unknown hadith locator ' + path)


def diyanet_tafsir_key(parts):
    """Keep the passage in the identity, independent of query parameter order."""
    args = parse_qs(parts.query, strict_parsing=True, keep_blank_values=True)
    if (parts.scheme != 'https' or parts.netloc != 'kuran.diyanet.gov.tr'
            or parts.path != '/kuran' or parts.fragment or set(args) != {'sure', 'ayet', 'mode'}
            or args.get('mode') != ['tefsir']):
        raise ValueError('Unexpected Diyanet tafsir URL')
    pair = []
    for key, maximum in [('sure', 114), ('ayet', 286)]:
        values = args[key]
        if len(values) != 1 or not re.fullmatch(r'[1-9][0-9]{0,2}', values[0]) or int(values[0]) > maximum:
            raise ValueError('Invalid or ambiguous Diyanet passage')
        pair.append(values[0])
    return 'diyanet:kuran-yolu:' + ':'.join(pair)


# A displayed locator must match its own destination before deduplication.
# Alternative spellings are editorial data, not a general fuzzy match.
SURAH_NAMES = {
    14: {'İbrâhim'}, 25: {'Furkān'}, 40: {'Mü’min', 'Gâfir'}, 46: {'Ahkāf'},
    62: {'Cuma'}, 63: {'Münâfikūn'}, 76: {'İnsan'}, 84: {'İnşikāk'}, 88: {'Gāşiye'},
}
COMMENTARY_NAMES = {
    '16': {'Tefsîrü’l-müyesser', 'el-Müyesser'}, '91': {'Sa‘dî'},
    'diyanet': {'Diyanet Kur’an Yolu'},
}
COLLECTION_NAMES = {
    'bukhari': 'Buhârî', 'muslim': 'Müslim', 'abudawud': 'Ebû Dâvûd',
    'tirmidhi': 'Tirmizî', 'ibnmajah': 'İbn Mâce', 'nasai': 'Nesâî',
    'ahmad': 'Ahmed b. Hanbel', 'malik': 'Muvatta’ · Namaz vakitleri',
}
# Each entry names one linked report, using the reference line on its page.
# Book / report locators in the linked edition are included for cross-checking.
COMBINED = {
    'hadith:bukhari:2731': ['2732'],
    'hadith:bukhari:3567': ['3568'],  # Book 61, Hadith 77
    'hadith:bukhari:4452': ['4453', '4454'],
    'hadith:bukhari:5641': ['5642'],  # Book 75, Hadith 2
    'hadith:muslim:963a': ['963b'],  # Book 11, Hadith 109
}


class LessonLinks(HTMLParser):
    """Keep source order and decode entities exactly once, including inside href."""
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.label = []

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        values = [v for k, v in attrs if k == 'href']
        if self.href is not None or len(values) != 1 or not values[0]:
            raise ValueError('Ambiguous lesson anchor')
        self.href, self.label = values[0], []
        if self.href.startswith(('#', '/')) and not self.href.startswith(('//', '/\\')):
            return
        if not self.href.startswith('https://') or any(c.isspace() for c in self.href):
            raise ValueError('Unexpected lesson link: ' + self.href)

    def handle_data(self, text):
        if self.href is not None:
            self.label.append(text)

    def handle_endtag(self, tag):
        if tag != 'a':
            return
        if self.href is None:
            raise ValueError('Unexpected end of anchor')
        if self.href.startswith('https://'):
            label = ' '.join(''.join(self.label).split())
            if not label:
                raise ValueError('Missing source label: ' + self.href)
            self.links.append((self.href, label))
        self.href = None


def lesson_links(body):
    parser = LessonLinks()
    parser.feed(body)
    parser.close()
    if parser.href is not None:
        raise ValueError('Unclosed lesson anchor')
    return parser.links


def surah_index():
    rows = doc(SITE / 'kuran.json')
    if ([r['number'] for r in rows] != list(range(1, 115))
            or sum(r['verses'] for r in rows) != 6236
            or not all(type(r['verses']) is int and r['verses'] > 0 for r in rows)):
        raise ValueError('Invalid chapter index')
    return {r['number']: r for r in rows}


def check_locator(key, label, chapters):
    """Cross-check a Turkish citation. Does not judge meaning, grading or rights."""
    if key.startswith('hadith:'):
        _, collection, number = key.split(':')
        titles = {COLLECTION_NAMES[collection]}
        if collection in ('muslim', 'bukhari'):
            titles.add('Sahîh-i ' + COLLECTION_NAMES[collection])
        numbers = {number}
        if key in COMBINED:
            numbers.update(number + dash + COMBINED[key][-1] for dash in ('–', '-'))
        locator = re.sub(r' (?:—|·) [^\d]+$', '', label)
        if not any(locator == name + ' ' + n for name in titles for n in numbers):
            raise ValueError('Hadith citation mismatch')
        return

    edition = None
    if key.startswith('tafsir:'):
        _, edition, passage = key.split(':', 2)
    elif key.startswith('diyanet:kuran-yolu:'):
        edition, passage = 'diyanet', key.split(':', 2)[2]
    elif key.startswith('q:'):
        passage = key[2:]
    else:
        return
    if edition:
        title, sep, label = label.partition(' · ')
        if not sep or title not in COMMENTARY_NAMES[edition]:
            raise ValueError('Commentary edition mismatch')
    chapter, _, verses = passage.partition(':')
    if not re.fullmatch(r'[1-9][0-9]{0,2}', chapter) or int(chapter) not in chapters:
        raise ValueError('Invalid chapter')
    number = int(chapter)
    names = {chapters[number]['name']} | SURAH_NAMES.get(number, set())
    if not edition:
        names.add('Kur’ân')
    name, _, printed = label.rpartition(' ')
    if name not in names or printed.replace('/', ':').replace('–', '-') != passage:
        raise ValueError('Chapter name or verse citation mismatch')
    if verses:
        if not re.fullmatch(r'[1-9][0-9]{0,2}(?:-[1-9][0-9]{0,2})?', verses):
            raise ValueError('Invalid verse notation')
        first, _, last = verses.partition('-')
        if (last and int(first) >= int(last)) or int(last or first) > chapters[number]['verses']:
            raise ValueError('Verse outside chapter or reversed interval')


def build(records=None):
    """Optionally expose exact lesson fragments for the private, restorable archive."""
    topics = inventory()
    surahs = surah_index()
    areas = doc(SITE / 'curriculum.json')['areas']
    academy = read(SITE / 'akademi.html')
    foundations = read(SITE / 'iman-islam.html')
    sources, index, lessons, chapters, order = [], {}, [], {}, []
    def add(code, title, question, path, body):
        assert '<summary>Cevabı göster</summary>' in body, code
        refs = []
        for url, label in lesson_links(body):
            parts = urlsplit(url)
            kind = 'Güncel meseleler' if url in CASES else 'Yaşam ve bakım' if url in LIFE else 'Dijital dünya ve felsefe' if url in DIGITAL else 'Bilim ve yöntem' if url in SCIENCE else 'Dinler ve doğa' if url in FIELDS else 'Hukuk ve haklar' if url in LAW else 'Araştırma ve ekonomi' if url in STUDY else 'Kurul ve belge' if url in DOCUMENTS else 'Eğitim ve sağlık' if url in LEARNING else 'Resmî rehber' if url in GUIDES else KINDS[parts.netloc]
            key = url
            if parts.netloc == 'quran.com' and '/tafsirs/' in parts.path:
                kind = 'Tefsir'
                key = tafsir_key(parts)
            elif parts.netloc == 'quran.com':
                match = re.fullmatch(r'/(\d+)(?:[/:](\d+(?:-\d+)?))?', parts.path)
                if not match or parts.fragment or parts.query not in ('', 'translations=77'):
                    raise ValueError(f'{code}: unexpected Quran URL {url}')
                key = 'q:' + ':'.join(filter(None, match.groups()))
            elif parts.netloc == 'sunnah.com':
                assert not parts.query and not parts.fragment, url
                key = hadith_key(parts.path)
            elif parts.netloc == 'kuran.diyanet.gov.tr':
                key = diyanet_tafsir_key(parts)
                if key in index and sources[index[key]]['url'] != url:
                    raise ValueError('Multiple URL forms for ' + key)
            elif kind == 'Güncel meseleler':
                key = CASES[url]
            elif kind == 'Yaşam ve bakım':
                key = LIFE[url]
            elif kind == 'Dijital dünya ve felsefe':
                key = DIGITAL[url]
            elif kind == 'Bilim ve yöntem':
                key = SCIENCE[url]
            elif kind == 'Dinler ve doğa':
                key = FIELDS[url]
            elif kind == 'Hukuk ve haklar':
                key = LAW[url]
            elif kind == 'Araştırma ve ekonomi':
                key = STUDY[url]
            elif kind == 'Kurul ve belge':
                key = DOCUMENTS[url]
            elif kind == 'Eğitim ve sağlık':
                key = LEARNING[url]
            elif kind == 'Resmî rehber':
                key = GUIDES[url]
            elif kind == 'Makale':
                if url != 'https://dergipark.org.tr/tr/pub/karataysad/article/807069':
                    raise ValueError('Unreviewed journal locator')
                key = 'dergipark:karataysad:807069'
            elif kind == 'TDV':
                key = 'tdv:' + parts.path[1:]
            else:
                key = {
                    'www.deadseascrolls.org.il':'ms:dead-sea-scrolls:featured',
                    'www.codexsinaiticus.org':'ms:codex-sinaiticus:overview',
                    'namaz.diyanet.gov.tr':'diyanet:namaz-ilmihali:144',
                    'dijital.diyanet.gov.tr':'diyanet:4218:147',
                    'hacumre.diyanet.gov.tr':'diyanet:hac-umre',
                    'www.moh.gov.sa':'sa-moh:pilgrims-health'
                }[parts.netloc]
                if key in index:
                    assert sources[index[key]]['url'] == url, 'Assign a distinct locator'
            try:
                check_locator(key, label, surahs)
            except ValueError as exc:
                raise ValueError(f'{code}: {label!r} -> {url}: {exc}') from exc
            if key not in index:
                index[key] = len(sources)
                sources.append(dict(id=key, kind=kind, label=label, url=url))
            elif parts.netloc == 'quran.com' and parts.query == 'translations=77':
                # Same passage. Prefer a named surah and the explicitly selected Turkish translation.
                sources[index[key]].update(label=label, url=url)
            if index[key] not in refs:
                refs.append(index[key])
        assert refs, code
        if records is not None:
            records[code] = body
        lessons.append(dict(id=code, title=title, question=visible(question), url=path, refs=refs))
        if re.fullmatch(r'IG-1[123]-T[0-9]{3}', code):
            term = re.search(r'<div class="ig-term"><bdi lang="ar" dir="rtl">([^<]+)</bdi><span>([^<]+)</span></div>', body)
            assert term and '<section class="ig-case">' in body and len(refs) >= 2, code
            ar, tr = (unescape(x) for x in term.groups())
            assert ar and tr and ar in visible(body) and tr in visible(body)
            lessons[-1]['term'] = dict(ar=ar, tr=tr)

    for slug, title, body in re.findall(r'<article class="card" id="([^"]+)">.*?<h3>(.*?)</h3>(.*?)</article>', foundations, re.S):
        add('IG-F-'+slug, visible(title), re.search(r'<h4>(.*?)</h4>', body)[1],
            '/iman-islam.html#'+slug, body)
    assert len(lessons) == 11
    matches = re.findall(r'<details class="area" id="a(\d+)">(.*?)</ol>', academy, re.S)
    assert len(matches) == len(areas) >= 44
    for (num, body), area in zip(matches, areas):
        number = int(num)
        assert number == area['id']
        intro = body.split('<ol', 1)[0]
        add(f'IG-{number:02d}', area['title'], re.search(r'<h4>(.*?)</h4>', intro)[1],
            '/akademi#a'+num, intro)
        rows = re.findall(r'<li>(\d+)\.(\d+) · (.*?)</li>', body)
        assert len(rows) == len(area['topics'])
        for i, (n, m, cell) in enumerate(rows, 1):
            key = f'IG-{number:02d}-T{i:03d}'
            title = visible(cell)
            assert (n, int(m), title) == (num, i, area['topics'][i-1]), key
            order.append((key, number, title))
            if '<a ' not in cell:
                continue
            url = re.search(r'class="sublesson" href="(/[-a-z0-9]+\.html#[-a-z0-9]+)"', cell)[1]
            filename, slug = url[1:].split('#')
            if filename not in chapters:
                page = read(SITE / filename)
                assert 'noindex,nofollow' in page and '<script' not in page and '<form' not in page
                assert 'bağımsız ilmî inceleme bekliyor' in page.lower(), filename
                anchors = re.findall(r' id="([^"]+)"', page)
                assert len(anchors) == len(set(anchors))
                assert set(re.findall(r'href="#([^"]+)"', page)) <= set(anchors)
                chapters[filename] = dict(re.findall(r'<article id="([^"]+)"[^>]*>(.*?)</article>', page, re.S))
            article = chapters[filename].pop(slug)
            heading = re.search(r'<h2>(.*?)</h2>', article)[1]
            if number != 14:
                assert f'<span>{n}.{m}</span>' in article and 'Şimdi sen dene' in article
                assert len(visible(re.search(r'<h2>.*?</h2>\s*<p>(.*?)</p>', article)[1])) >= 125
                assert visible(heading) == unescape(re.search(r'data-question="([^"]+)"', cell)[1])
            if number in (15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44):
                for marker in ('class="ig-case"', 'class="practice-question"', '<summary>Cevabı göster</summary>'):
                    assert marker in article, (key, marker)
            add(key, title, heading, url, article)
            if number in (15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44):
                assert len(lessons[-1]['refs']) >= 2, key
    assert not any(chapters.values()), 'A chapter contains an unlinked article'
    assert order == [(r['id'], r['area_id'], r['title']) for r in topics]
    assert len(lessons) == 473
    linked = {item['id'] for item in lessons}
    for n, size in [(7,9),(8,9),(9,9),(10,8),(11,8),(12,10),(13,8),(15,9),(16,9),(17,10),(21,9),(22,11),(23,8),(24,9),(25,10),(26,10),(27,9),(28,10),(29,11),(30,8),(31,10),(32,12),(33,11),(34,10),(35,10),(36,10),(37,8),(38,10),(39,8),(40,9),(41,10),(42,8),(43,10),(44,10)]:
        assert {f'IG-{n:02d}-T{i:03d}' for i in range(1,size+1)} <= linked
    assert len(sources) == len({s['id'] for s in sources}) >= 354
    terms = [l for l in lessons if 'term' in l]
    assert len(terms) >= 26 and len(terms) == len({l['term']['ar'] for l in terms})
    glossary = read(SITE/'bilgi-bankasi.html').split('id="terimler"', 1)[1].split('</section>', 1)[0]
    glossary_rows = re.findall(r'<a href="([^"]+)"><bdi dir="rtl" lang="ar">([^<]+)</bdi><span>([^<]+)</span></a>', glossary)
    assert [(url, unescape(ar), unescape(tr)) for url,ar,tr in glossary_rows] == [
        (l['url'], l['term']['ar'], l['term']['tr']) for l in terms]
    for lesson in lessons:
        keys = {sources[i]['id'] for i in lesson['refs']}
        for key in keys:
            if key.startswith('diyanet:kuran-yolu:'):
                assert 'q:' + key.removeprefix('diyanet:kuran-yolu:') in keys, lesson['id']
        if lesson['id'] == 'IG-F-peygamberlere-iman':
            assert 'diyanet:kuran-yolu:40:78' in keys
        tafsirs = [key.split(':', 2) for key in keys if key.startswith('tafsir:')]
        assert all('q:'+passage in keys for _, edition, passage in tafsirs), lesson['id']
        if lesson['id'].startswith(('IG-21-T','IG-22-T')):
            assert {'16','91'} <= {edition for _,edition,_ in tafsirs}, lesson['id']
        if lesson['id'].startswith(('IG-23-T','IG-25-T','IG-26-T','IG-27-T','IG-28-T','IG-30-T','IG-31-T','IG-32-T','IG-33-T','IG-34-T','IG-35-T','IG-36-T','IG-37-T','IG-38-T','IG-39-T','IG-40-T','IG-41-T','IG-42-T')) and any(x.startswith('q:') for x in keys):
            assert {'16','91'} <= {edition for _,edition,_ in tafsirs}, lesson['id']
        if lesson['id'].startswith(('IG-22-T','IG-23-T')):
            assert any(key.startswith('hadith:') for key in keys), lesson['id']
        if lesson['id']=='IG-26-T009':
            assert {'guide:who-support','guide:who-health'} <= keys
        if lesson['id']=='IG-26-T010':
            assert 'guide:un-legal' in keys
        if lesson['id'].startswith('IG-28-T'):
            assert any(k.startswith('education:') for k in keys)
        if lesson['id']=='IG-27-T008':
            assert {'education:pants','education:listen','education:rights'} <= keys
        if lesson['id']=='IG-28-T006':
            assert {'education:ocd','education:ocdguide','tdv:vesvese','hadith:bukhari:5269'} <= keys
        if lesson['id'].startswith('IG-29-T'):
            assert sum(k.startswith('education:') for k in keys) >= 2
        if lesson['id'].startswith('IG-30-T'):
            assert any(k.startswith(('education:', 'record:')) for k in keys)
        if lesson['id']=='IG-29-T007':
            assert {'education:aid','education:ems'} <= keys
        if lesson['id']=='IG-30-T003':
            assert {'q:5:3','hadith:muslim:1955a','record:iifa','record:iifa2'} <= keys
        if lesson['id']=='IG-30-T008':
            assert {'record:muis','record:validate'} <= keys
        if lesson['id'].startswith(('IG-31-T','IG-32-T','IG-33-T','IG-34-T','IG-35-T','IG-36-T','IG-37-T','IG-38-T','IG-39-T','IG-40-T','IG-41-T','IG-42-T')):
            for key in (k[2:] for k in keys if k.startswith('q:')):
                assert {'tafsir:16:'+key, 'tafsir:91:'+key} <= keys, lesson['id']
        if lesson['id']=='IG-32-T012':
            assert {'study:coins','study:coins2','q:17:36'} <= keys
        if lesson['id']=='IG-32-T010':
            assert {'q:2:280','q:2:282','hadith:bukhari:2400'} <= keys
        if lesson['id']=='IG-33-T006':
            assert {'q:4:7','q:4:11','q:4:12'} <= keys
        if lesson['id']=='IG-33-T011':
            assert {'law:tmk','q:4:11','q:4:12'} <= keys
        if lesson['id']=='IG-35-T004':
            assert {'field:torah','q:2:83'} <= keys
        if lesson['id']=='IG-35-T005':
            assert {'field:church','q:4:171'} <= keys
        if lesson['id']=='IG-36-T010':
            assert {'field:animal','hadith:bukhari:3318','hadith:bukhari:2363'} <= keys
        if lesson['id'].startswith(('IG-37-T','IG-38-T')):
            assert any(k.startswith('science:') for k in keys) and any(k.startswith('q:') for k in keys)
        if lesson['id']=='IG-37-T001':assert {'q:3:190','q:3:191','science:nas1'} <= keys
        if lesson['id']=='IG-38-T008':assert {'q:12:67','q:12:68','science:stats'} <= keys
        if lesson['id'].startswith(('IG-39-T','IG-40-T')):
            assert any(k.startswith('digital:') for k in keys) and any(k.startswith('q:') for k in keys)
        if lesson['id']=='IG-39-T001':assert {'q:17:36','q:49:6','digital:ai'} <= keys
        if lesson['id']=='IG-40-T009':assert {'q:27:27','q:49:6','digital:lateral'} <= keys
        if lesson['id'].startswith(('IG-41-T','IG-42-T')):
            assert any(k.startswith('hadith:') for k in keys) and any(k.startswith('q:') for k in keys)
        if lesson['id']=='IG-41-T001':assert {'q:16:78','hadith:bukhari:5467','life:newborn'} <= keys
        if lesson['id']=='IG-42-T008':assert {'q:59:10','hadith:muslim:1631','hadith:muslim:963a'} <= keys
        if lesson['id'].startswith(('IG-43-T','IG-44-T')):
            # A commentary may cover several adjacent verses at its canonical starting URL.
            grouped = {('91','23:100'):'23:99', ('16','84:8'):'84:7', ('16','72:27'):'72:26'}
            ayahs = {k[2:] for k in keys if k.startswith('q:')}
            assert len(ayahs) >= 2
            for verse in ayahs:
                for edition in ('16','91'):
                    passage = grouped.get((edition, verse), verse)
                    assert 'tafsir:'+edition+':'+passage in keys, lesson['id']
            if lesson['id'].startswith('IG-43-T'):
                assert any(k.startswith('hadith:') for k in keys)
        if lesson['id']=='IG-43-T001':assert {'q:23:99','q:23:100','hadith:bukhari:1379'} <= keys
        if lesson['id']=='IG-44-T010':assert {'cases:ifta','hadith:bukhari:100','q:17:36'} <= keys
    assert set(CASES.values()) <= set(index)
    assert set(LIFE.values()) <= set(index)
    assert set(DIGITAL.values()) <= set(index)
    assert set(SCIENCE.values()) <= set(index)
    assert set(FIELDS.values()) <= set(index)
    assert set(LAW.values()) <= set(index)
    assert set(STUDY.values()) <= set(index)
    assert set(DOCUMENTS.values()) <= set(index)
    assert set(LEARNING.values()) <= set(index)
    assert set(GUIDES.values()) <= set(index)
    book_map = read(SITE/'hadis-kulliyati-dersleri.html').split('<details class="ig-map">')[1].split('</details>')[0]
    report_links = re.findall(r'href="https://sunnah.com(/[^"]+)"',book_map)
    report_ids = {hadith_key(path) for path in report_links}
    assert len(report_links) == len(report_ids) == 8 and report_ids <= set(index)
    assert len({key.split(':')[1] for key in report_ids}) == 7
    # A combined record is a single citation, retrievable by every number on its page.
    # Muslim 686 opens the full 686a report. Keep the legacy lookup, never merge 686b.
    lookups = {**COMBINED, 'hadith:muslim:686a': ['686']}
    assert set(lookups) <= set(index)
    aliases = set()
    for source in sources:
        if source['id'] in lookups:
            source['also_numbered'] = lookups[source['id']]
            for number in source['also_numbered']:
                if not re.fullmatch(r'[1-9][0-9]*[a-z]?', number):
                    raise ValueError('Invalid additional hadith number')
                alias = source['id'].rsplit(':', 1)[0] + ':' + number
                assert alias not in index and alias not in aliases
                aliases.add(alias)
        if source['id'] in report_ids:
            source['concordance'] = 'Niyet hadisi'
        if source['id'] in GRADING:
            source['assessments'] = GRADING[source['id']]
    assert set(GRADING) <= set(index)
    for field in ('id', 'url', 'question'):
        counts = Counter(row[field] for row in lessons)
        assert max(counts.values()) == 1, [key for key in counts if counts[key] > 1]
    for path in ('index.html', 'akademi.html'):
        assert 'href="/bilgi-bankasi.html"' in read(SITE / path)
    return dict(schema=2, language='tr', review='pending', rights_review='pending',
                production_ready=False, lessons=lessons, sources=sources)


if __name__ == '__main__':
    records = {}
    data = build(records)
    text = {key: visible(re.sub(r'<nav\b.*?</nav>', '', body, flags=re.S)) for key, body in records.items()}
    fulltext = json.dumps(text, ensure_ascii=False, separators=(',', ':')) + '\n'
    search = SITE / 'ders-metinleri.json'
    contents = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
    dest = SITE / 'ders-katalogu.json'
    # File comparison is local. Refresh its expected bytes together with the index.
    from hashlib import sha256
    proof = SITE / 'yayin-kontrol.html'
    page = read(proof)
    old_digests = re.findall(r'<option value="([0-9a-f]{64})">', page)
    assert len(old_digests) == len(set(old_digests)) == 2
    expected = dict(zip(old_digests, (sha256(t.encode()).hexdigest() for t in (contents, fulltext))))
    updated = re.sub(r'(?<![a-z0-9])[a-f0-9]{64}(?![a-z0-9])', lambda m:expected.get(m[0],m[0]), page)
    if sys.argv[1:] == ['--check']:
        assert page == updated, 'File reference changed' 
        assert read(search) == fulltext, 'Out-of-date search index'
        assert read(dest) == contents, 'Run python scripts/build_lesson_catalog.py and review the diff'
    elif len(sys.argv) == 1:
        search.write_text(fulltext, encoding='utf-8')
        if page != updated:
            proof.write_text(updated, encoding='utf-8')
        dest.write_text(contents, encoding='utf-8')
    else:
        raise SystemExit('Usage: build_lesson_catalog.py [--check]')
    print(len(data['lessons']), 'draft lessons,', len(data['sources']), 'source records,',
          sum(len(x['refs']) for x in data['lessons']), 'distinct lesson/source pairs')
