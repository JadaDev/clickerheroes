"""What each raw Clicker Heroes save field actually does, in 20 languages."""

ORDER = [
    "en", "zh", "es", "hi", "ar", "pt", "bn", "ru", "ja", "fr",
    "de", "ko", "tr", "vi", "it", "pl", "uk", "nl", "id", "th",
]


def row(*parts: str) -> dict[str, str]:
    if len(parts) != 20:
        raise ValueError(f"{len(parts)} parts, first={parts[0][:48]!r}")
    return dict(zip(ORDER, parts))


def fill(template: dict[str, str], slot: dict[str, str]) -> dict[str, str]:
    return {code: template[code].format(slot[code]) for code in ORDER}


def noun(template: dict[str, str], *slots: dict[str, str]) -> dict[str, str]:
    return {code: template[code].format(*(item[code] for item in slots)) for code in ORDER}


GLOSSARY: dict[str, dict[str, str]] = {}


def put(key: str, text: dict[str, str]) -> None:
    GLOSSARY[key] = text


OPENED = row(
    "You have opened the {0} tab at least once.",
    "你至少打开过一次{0}标签。",
    "Has abierto la pestaña {0} al menos una vez.",
    "आपने {0} टैब कम से कम एक बार खोला है।",
    "فتحت تبويب {0} مرة واحدة على الأقل.",
    "Você abriu a aba {0} pelo menos uma vez.",
    "আপনি অন্তত একবার {0} ট্যাব খুলেছেন।",
    "Вы хотя бы раз открывали вкладку «{0}».",
    "{0}タブを一度は開いています。",
    "Vous avez ouvert l'onglet {0} au moins une fois.",
    "Sie haben den Tab „{0}“ mindestens einmal geöffnet.",
    "{0} 탭을 한 번 이상 열었습니다.",
    "{0} sekmesini en az bir kez açtınız.",
    "Bạn đã mở tab {0} ít nhất một lần.",
    "Hai aperto la scheda {0} almeno una volta.",
    "Karta {0} została otwarta co najmniej raz.",
    "Ви хоча б раз відкривали вкладку «{0}».",
    "U hebt het tabblad {0} minstens één keer geopend.",
    "Anda pernah membuka tab {0} setidaknya sekali.",
    "คุณเปิดแท็บ{0}อย่างน้อยหนึ่งครั้งแล้ว",
)

SEEN = row(
    "The game has already shown you this: {0}.",
    "游戏已经向你显示过：{0}。",
    "El juego ya te ha mostrado esto: {0}.",
    "खेल आपको यह पहले ही दिखा चुका है: {0}.",
    "أظهر لك اللعبة هذا من قبل: {0}.",
    "O jogo já mostrou isto para você: {0}.",
    "গেম আপনাকে এটা আগেই দেখিয়েছে: {0}।",
    "Игра уже показывала вам это: {0}.",
    "これは既に表示済みです：{0}。",
    "Le jeu vous a déjà montré ceci : {0}.",
    "Das Spiel hat Ihnen das schon gezeigt: {0}.",
    "게임이 이미 이것을 보여 줬습니다: {0}.",
    "Oyun bunu size zaten gösterdi: {0}.",
    "Trò chơi đã cho bạn thấy điều này: {0}.",
    "Il gioco ti ha già mostrato questo: {0}.",
    "Gra już to pokazała: {0}.",
    "Гра вже показувала вам це: {0}.",
    "Het spel heeft u dit al getoond: {0}.",
    "Game sudah menunjukkan ini kepada Anda: {0}.",
    "เกมได้แสดงสิ่งนี้ให้คุณแล้ว: {0}",
)

NOTICE_OFF = row(
    "You have turned off notifications for {0}.",
    "你已经关掉了{0}的通知。",
    "Has desactivado los avisos de {0}.",
    "आपने {0} की सूचनाएँ बंद कर दी हैं।",
    "أوقفت تنبيهات {0}.",
    "Você desligou os avisos de {0}.",
    "আপনি {0}-এর বিজ্ঞপ্তি বন্ধ করেছেন।",
    "Вы выключили уведомления: {0}.",
    "{0}の通知をオフにしています。",
    "Vous avez coupé les notifications : {0}.",
    "Sie haben die Hinweise für {0} ausgeschaltet.",
    "{0} 알림을 껐습니다.",
    "{0} bildirimlerini kapattınız.",
    "Bạn đã tắt thông báo về {0}.",
    "Hai disattivato le notifiche per {0}.",
    "Wyłączono powiadomienia: {0}.",
    "Ви вимкнули сповіщення: {0}.",
    "U hebt meldingen voor {0} uitgezet.",
    "Anda mematikan pemberitahuan {0}.",
    "คุณปิดการแจ้งเตือนของ{0}แล้ว",
)

ANALYTICS = row(
    "Analytics only: {0}. It does not change damage, gold, or souls.",
    "仅用于统计：{0}。不会改变伤害、金币或灵魂。",
    "Solo analítica: {0}. No cambia el daño, el oro ni las almas.",
    "केवल आँकड़ों के लिए: {0}. इससे क्षति, सोना या आत्मा नहीं बदलती।",
    "للإحصاء فقط: {0}. لا يغيّر الضرر ولا الذهب ولا الأرواح.",
    "Só análise: {0}. Não muda dano, ouro nem almas.",
    "শুধু পরিসংখ্যান: {0}। ক্ষতি, সোনা বা আত্মা বদলায় না।",
    "Только аналитика: {0}. Не влияет на урон, золото и души.",
    "統計専用です：{0}。ダメージ、ゴールド、ソウルは変わりません。",
    "Statistique seulement : {0}. Cela ne change ni les dégâts, ni l'or, ni les âmes.",
    "Nur Statistik: {0}. Schaden, Gold und Seelen bleiben gleich.",
    "통계용입니다: {0}. 피해, 골드, 영혼은 바뀌지 않습니다.",
    "Yalnızca istatistik: {0}. Hasarı, altını veya ruhları değiştirmez.",
    "Chỉ để thống kê: {0}. Không đổi sát thương, vàng hay linh hồn.",
    "Solo statistica: {0}. Non cambia danni, oro o anime.",
    "Tylko analityka: {0}. Nie zmienia obrażeń, złota ani dusz.",
    "Лише аналітика: {0}. Не змінює шкоду, золото чи душі.",
    "Alleen statistiek: {0}. Het verandert schade, goud of zielen niet.",
    "Hanya analitik: {0}. Tidak mengubah kerusakan, emas, atau jiwa.",
    "ใช้เก็บสถิติเท่านั้น: {0} ไม่เปลี่ยนความเสียหาย ทอง หรือวิญญาณ",
)

WHEN = row(
    "{0} Unix time in milliseconds. 0 means this has not happened.",
    "{0}以毫秒计的 Unix 时间。0 表示还没发生。",
    "{0} Hora Unix en milisegundos. 0 significa que aún no ha pasado.",
    "{0} मिलीसेकंड में Unix समय। 0 का अर्थ है कि यह अभी नहीं हुआ।",
    "{0} وقت يونكس بالميلي ثانية. 0 يعني أن هذا لم يحدث.",
    "{0} Hora Unix em milissegundos. 0 significa que isto ainda não aconteceu.",
    "{0} মিলিসেকেন্ডে Unix সময়। 0 মানে এখনও হয়নি।",
    "{0} Время Unix в миллисекундах. 0 значит, что этого ещё не было.",
    "{0}ミリ秒のUnix時刻です。0 はまだ起きていないという意味です。",
    "{0} Heure Unix en millisecondes. 0 veut dire que ce n'est pas encore arrivé.",
    "{0} Unix-Zeit in Millisekunden. 0 heißt, dass es noch nicht passiert ist.",
    "{0} 밀리초 단위 Unix 시간입니다. 0은 아직 없다는 뜻입니다.",
    "{0} Milisaniye cinsinden Unix zamanı. 0, bunun henüz olmadığını gösterir.",
    "{0} Thời gian Unix theo mili giây. 0 nghĩa là việc này chưa xảy ra.",
    "{0} Ora Unix in millisecondi. 0 significa che non è ancora successo.",
    "{0} Czas Unix w milisekundach. 0 znaczy, że to jeszcze nie zaszło.",
    "{0} Час Unix у мілісекундах. 0 означає, що цього ще не було.",
    "{0} Unix-tijd in milliseconden. 0 betekent dat dit nog niet is gebeurd.",
    "{0} Waktu Unix dalam milidetik. 0 berarti ini belum terjadi.",
    "{0} เวลา Unix เป็นมิลลิวินาที 0 หมายถึงยังไม่เคยเกิดขึ้น",
)

ENDS = row(
    "{0} Unix time in milliseconds. 0 means it is not running.",
    "{0}以毫秒计的 Unix 时间。0 表示没有在生效。",
    "{0} Hora Unix en milisegundos. 0 significa que no está activo.",
    "{0} मिलीसेकंड में Unix समय। 0 का अर्थ है कि यह चालू नहीं है।",
    "{0} وقت يونكس بالميلي ثانية. 0 يعني أنه لا يعمل.",
    "{0} Hora Unix em milissegundos. 0 significa que não está ativo.",
    "{0} মিলিসেকেন্ডে Unix সময়। 0 মানে এটা চলছে না।",
    "{0} Время Unix в миллисекундах. 0 значит, что эффект не действует.",
    "{0}ミリ秒のUnix時刻です。0 は今動いていないという意味です。",
    "{0} Heure Unix en millisecondes. 0 veut dire que ce n'est pas actif.",
    "{0} Unix-Zeit in Millisekunden. 0 heißt, dass es nicht aktiv ist.",
    "{0} 밀리초 단위 Unix 시간입니다. 0은 지금 꺼져 있다는 뜻입니다.",
    "{0} Milisaniye cinsinden Unix zamanı. 0, bunun çalışmadığını gösterir.",
    "{0} Thời gian Unix theo mili giây. 0 nghĩa là nó không đang chạy.",
    "{0} Ora Unix in millisecondi. 0 significa che non è attivo.",
    "{0} Czas Unix w milisekundach. 0 znaczy, że to nie działa.",
    "{0} Час Unix у мілісекундах. 0 означає, що це не діє.",
    "{0} Unix-tijd in milliseconden. 0 betekent dat het niet actief is.",
    "{0} Waktu Unix dalam milidetik. 0 berarti ini tidak sedang berjalan.",
    "{0} เวลา Unix เป็นมิลลิวินาที 0 หมายถึงไม่ได้ทำงานอยู่",
)

IDLE = row(
    "{0} While the skill is off, this sits at its idle value.",
    "{0}技能没开时，这里停在空闲数值。",
    "{0} Mientras la habilidad está apagada, queda en su valor de reposo.",
    "{0} कौशल बंद होने पर यह निष्क्रिय मान पर रहता है।",
    "{0} حين تكون المهارة مطفأة يبقى هذا عند قيمة الخمول.",
    "{0} Com a habilidade desligada, fica no valor de repouso.",
    "{0} দক্ষতা বন্ধ থাকলে এটি নিষ্ক্রিয় মানে থাকে।",
    "{0} Пока умение выключено, здесь значение покоя.",
    "{0}スキルがオフのあいだは待機の値のままです。",
    "{0} Tant que la compétence est inactive, la valeur reste au repos.",
    "{0} Solange die Fähigkeit aus ist, steht hier der Ruhewert.",
    "{0} 스킬이 꺼져 있으면 대기 값으로 있습니다.",
    "{0} Yetenek kapalıyken bu, boştaki değerde durur.",
    "{0} Khi kỹ năng tắt, giá trị này nằm ở mức nghỉ.",
    "{0} Con l'abilità spenta, resta al valore di riposo.",
    "{0} Gdy umiejętność jest wyłączona, zostaje wartość spoczynkowa.",
    "{0} Поки вміння вимкнене, тут значення спокою.",
    "{0} Zolang de vaardigheid uit staat, blijft dit op de rustwaarde.",
    "{0} Selama skill mati, ini berada di nilai diam.",
    "{0} ตอนสกิลปิด ค่านี้จะอยู่ที่ค่าปกติ",
)

import glossary_data  # noqa: E402, F401  — fills GLOSSARY
