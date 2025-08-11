import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Ваши данные
USER_INFO = {
    'name': 'Зотов Андрей',
    'title': 'Frontend-Developer',
    'photo_path': 'andrew.jpg',
    'about': 'Начинающий разработчик с практическими навыками в Python, JavaScript и создании 3D-игр на Unity. В ходе обучения освоил основы веб-разработки, включая создание сайтов. Быстро учусь, внимателен к деталям, умею работать с учебными проектами от идеи до реализации. Ищу команду, где смогу применять знания и развиваться в направлении разработки.Мой скромный гит-хаб: https://github.com/Zotowsky',
    'contacts': '📧 spartazotov@gmail.com\n📱 @zotoowsky\n🔗 https://github.com/Zotowsky?tab=repositories',
    'projects': {
        'Python': [
            'Телеграм бот-портфолио',
            'Телеграм бот с интеграцией DeepSeekAI',
            'Телеграм бот для отслеживания мастерства в онлайн-игре'
        ],
        'JavaScript': [
            'Сайт для кофейни(HTML, CSS, JavaScript)',
            'Сайт фитнес-клуба "Северный воин"',
        ],
    }
}

def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Обо мне", callback_data='about')],
        [InlineKeyboardButton("Мои проекты", callback_data='projects')],
        [InlineKeyboardButton("Контакты", callback_data='contacts')]
    ])

def projects_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Python", callback_data='projects_Python')],
        [InlineKeyboardButton("JavaScript", callback_data='projects_JavaScript')],
        [InlineKeyboardButton("Назад", callback_data='main_menu')]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    welcome_text = f"Привет, {user.first_name}!\nЭто моя визитка-бот."
    
    with open(USER_INFO['photo_path'], 'rb') as photo:
        # Сохраняем message_id отправленного сообщения с фото
        message = await update.message.reply_photo(
            photo=photo,
            caption=welcome_text,
            reply_markup=main_menu_keyboard()
        )
        context.user_data['last_message_id'] = message.message_id

async def send_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str, reply_markup=None):
    """Универсальная функция для отправки текстовых сообщений"""
    query = update.callback_query
    await query.answer()
    
    try:
        await context.bot.delete_message(
            chat_id=query.message.chat_id,
            message_id=context.user_data.get('last_message_id')
        )
    except Exception as e:
        logger.warning(f"Не удалось удалить сообщение: {e}")
    
    message = await context.bot.send_message(
        chat_id=query.message.chat_id,
        text=text,
        parse_mode='HTML',
        reply_markup=reply_markup
    )
    context.user_data['last_message_id'] = message.message_id

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    data = update.callback_query.data
    
    if data == 'about':
        text = f"<b>{USER_INFO['name']}</b>\n\n<i>{USER_INFO['title']}</i>\n\n{USER_INFO['about']}"
        await send_text_message(update, context, text, main_menu_keyboard())
    
    elif data == 'contacts':
        text = f"<b>Мои контакты:</b>\n\n{USER_INFO['contacts']}"
        await send_text_message(update, context, text, main_menu_keyboard())
    
    elif data == 'projects':
        text = "🛠 <b>Мои проекты</b>\n\nВыберите технологию:"
        await send_text_message(update, context, text, projects_menu_keyboard())
    
    elif data.startswith('projects_'):
        tech = data.split('_')[1]
        projects = "\n".join(f"{i+1}. {p}" for i, p in enumerate(USER_INFO['projects'][tech]))
        text = f"<b>Проекты на {tech}:</b>\n\n{projects}"
        await send_text_message(update, context, text, projects_menu_keyboard())
    
    elif data == 'main_menu':
        await send_text_message(update, context, "Выберите раздел:", main_menu_keyboard())

def main() -> None:
    application = Application.builder().token('8341109555:AAGe6jWl67hO2iv4PpaQ0MHtSV9bbWzB9zc').build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CallbackQueryHandler(button_click))
    
    application.run_polling()

if __name__ == '__main__':
    main()