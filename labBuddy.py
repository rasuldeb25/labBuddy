import asyncio
import logging
import sqlite3
from collections import deque  # For memory history
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.state import State, StatesGroup  # State Machine
from aiogram.fsm.context import FSMContext
from google import genai
from google.genai import types as genai_types  # Needed for structured history
import library
from aiogram.filters import Command, CommandStart, CommandObject, StateFilter

# --- CONFIGURATION ---
TELEGRAM_TOKEN = ''
GEMINI_KEY = ''
ADMIN_ID = 12345

# --- SETUP ---
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)
client = genai.Client(api_key=GEMINI_KEY)

# --- MEMORY STORAGE ---
# 1. State Machine (Modes)
class LabStates(StatesGroup):
    waiting_for_query = State()

# 2. Chat History (RAM)
# Key: user_id, Value: deque(maxlen=10) -> Stores last 5 conversation pairs
chat_histories = {}

# --- DATABASE ---
def init_db():
    conn = sqlite3.connect('lab_users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (
                     user_id
                     INTEGER
                     PRIMARY
                     KEY
                 )''')
    conn.commit()
    conn.close()


def add_user(user_id):
    conn = sqlite3.connect('lab_users.db')
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect('lab_users.db')
    c = conn.cursor()
    c.execute('SELECT user_id FROM users')
    users = [row[0] for row in c.fetchall()]
    conn.close()
    return users

init_db()

# --- MENUS ---
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🧬GROMACS Tools"), KeyboardButton(text="🐧Linux Cheats")],
        [KeyboardButton(text="🧠Ask AI / Fix Error")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Select tool..."
)

exit_ai_menu = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🔙Exit AI Mode")]],
    resize_keyboard=True,
    input_field_placeholder="Type your question..."
)

# --- 1. START ---
@dp.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()  # Reset any stuck modes
    add_user(message.from_user.id)
    await message.answer(
        "🧪Lab Buddy v2.0\n\n"
        "System Online. Select a module:",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

# --- 2. BROADCAST (Admin Only) ---
@dp.message(Command("broadcast"))
async def broadcast_handler(message: types.Message, command: CommandObject):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌Access Denied.")
        return

    msg_text = command.args
    if not msg_text:
        await message.answer("❌Usage: `/broadcast Message`")
        return

    users = get_all_users()
    count = 0
    await message.answer(f"📢Sending to {len(users)} users...")

    for user_id in users:
        try:
            await bot.send_message(user_id, msg_text)
            count += 1
            await asyncio.sleep(0.05)
        except:
            pass
    await message.answer(f"✅Sent to {count} users.")

# --- 3. HARDCODED TOOLS (Clears AI Mode) ---
@dp.message(F.text.in_({"🧬GROMACS Tools", "🐧Linux Cheats"}))
async def show_tools(message: types.Message, state: FSMContext):
    await state.clear()  # Force exit AI mode if they click a tool

    if "GROMACS" in message.text:
        buttons = [[InlineKeyboardButton(text=d["title"], callback_data=f"gmx_{k}")] for k, d in
                   library.GROMACS_DATA.items()]
        await message.answer("🧬GROMACS Toolkit:", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    else:
        buttons = [[InlineKeyboardButton(text=d["title"], callback_data=f"lin_{k}")] for k, d in
                   library.LINUX_DATA.items()]
        await message.answer("🐧Linux Toolkit:", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))

@dp.callback_query(F.data.startswith("gmx_") | F.data.startswith("lin_"))
async def show_details(callback: CallbackQuery):
    prefix, key = callback.data.split("_", 1)
    data = library.GROMACS_DATA.get(key) if prefix == "gmx" else library.LINUX_DATA.get(key)
    if not data: return

    text = f"{data['title']}\n\n📝 <b>Description:</b>\n{data['desc']}\n\n💻 <b>Code:</b>\n<pre><code>{data['code']}</code></pre>\n\n{data['example']}"

    rows = [[InlineKeyboardButton(text="🔙Back", callback_data=f"back_{prefix}")]]
    if "video" in data:
        rows.append([InlineKeyboardButton(text="🎬Watch Tutorial", url=data["video"])])

    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data.startswith("back_"))
async def go_back(callback: CallbackQuery):
    mode = callback.data.split("_")[1]
    if mode == "gmx":
        buttons = [[InlineKeyboardButton(text=d["title"], callback_data=f"gmx_{k}")] for k, d in
                   library.GROMACS_DATA.items()]
        await callback.message.edit_text("🧬GROMACS Toolkit:",
                                         reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    else:
        buttons = [[InlineKeyboardButton(text=d["title"], callback_data=f"lin_{k}")] for k, d in
                   library.LINUX_DATA.items()]
        await callback.message.edit_text("🐧Linux Toolkit:",
                                         reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    await callback.answer()

# --- 4. ENTER AI MODE ---
@dp.message(F.text == "🧠Ask AI / Fix Error")
async def enter_ai_mode(message: types.Message, state: FSMContext):
    # Set the state so subsequent messages go to the AI handler
    await state.set_state(LabStates.waiting_for_query)

    # Initialize history for this user if not exists
    user_id = message.from_user.id
    if user_id not in chat_histories:
        chat_histories[user_id] = deque(maxlen=10)  # Remember last 5 exchanges

    await message.answer(
        "🧠AI Mode Active\n"
        "Type your question or paste an error log.\n\n"
        "<i>Press 'Exit Ai Mode' to go back.</i>",
        reply_markup=exit_ai_menu,
        parse_mode="HTML"
    )

@dp.message(F.text == "🔙Exit AI Mode", StateFilter("*"))
async def exit_ai_mode(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        return

    await state.clear()
    await message.answer("🔌AI Disconnected.", reply_markup=main_menu)

# --- 5. AI HANDLER (Only works in AI Mode) ---
@dp.message(LabStates.waiting_for_query)
async def ai_conversation(message: types.Message):
    user_id = message.from_user.id
    user_text = message.text

    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        # 1. Build the Conversation Context
        system_instruction = (
            "You are a Senior Researcher in Molecular Dynamics, Computational Biophysics, and GROMACS. "
            "Your personality is: Cold, precise, efficient, and direct (German engineering style). "
            "\n\n"
            "FORMATTING RULES (Strictly for Telegram HTML):"
            "1. Do NOT use Markdown (no **, no ```, no #). Use HTML tags only."
            "2. Headers: Use <b>Bold Text</b> with an emoji (e.g., 🔹 <b>Concept</b>)."
            "3. Code: ALL commands/code must be wrapped in <pre><code> ... </code></pre>. This makes it copyable."
            "4. Emphasis: Use <i>italic</i> for file names or flags."
            "5. Lists: Use standard hyphens - for lists."
            "\n\n"
            "CONTENT RULES:"
            "1. No small talk. No 'Here is the code'. Just the solution."
            "2. If listing resources, keep it compact."
            "3. Answer: "
        )

        # 2. Convert history deque to Gemini format
        # Gemini expects a list of Content objects
        history_list = [genai_types.Content(role="user", parts=[genai_types.Part.from_text(text=system_instruction)])]

        # Append previous messages
        if user_id in chat_histories:
            for item in chat_histories[user_id]:
                history_list.append(item)

        # Append CURRENT user message
        history_list.append(genai_types.Content(role="user", parts=[genai_types.Part.from_text(text=user_text)]))

        # 3. Send to Gemini
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.0-flash",
            contents=history_list
        )

        ai_reply = response.text

        # 4. Save to History (User + AI)
        chat_histories[user_id].append(
            genai_types.Content(role="user", parts=[genai_types.Part.from_text(text=user_text)]))
        chat_histories[user_id].append(
            genai_types.Content(role="model", parts=[genai_types.Part.from_text(text=ai_reply)]))

        # 5. Send to User (Try HTML, fallback to plain)
        try:
            await message.answer(ai_reply, parse_mode="HTML")
        except:
            await message.answer(ai_reply, parse_mode=None)

    except Exception as e:
        await message.answer(f"⚠️Error: {e}", parse_mode="Markdown")

async def main():
    print("Lab Buddy v2.0 Running...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())