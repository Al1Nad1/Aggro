import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from d2_tb.config import Config, logger
from d2_tb.clients.opendota import OpenDotaClient
from d2_tb.clients.stratz import StratzClient
from d2_tb.rendering.scorecard import ScorecardRenderer
from d2_tb.storage.state import StateManager
from d2_tb.bot.handlers import BotHandlers
from d2_tb.bot.jobs import BackgroundJobs

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)


async def _error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Unhandled Telegram bot error:", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text("⚠️ Something went wrong while processing that request. Please try again.")
        except Exception:
            pass


async def run_bot() -> None:
    state = StateManager()
    opendota = OpenDotaClient()
    stratz = StratzClient()
    renderer = ScorecardRenderer()

    handlers = BotHandlers(state, opendota, renderer, stratz=stratz)
    jobs = BackgroundJobs(state, opendota, renderer)

    application = Application.builder().token(Config.TELEGRAM_TOKEN).build()
    application.add_error_handler(_error_handler)

    application.add_handler(CommandHandler("start", handlers.start))
    application.add_handler(CommandHandler("help", handlers.start))

    # Branch 1: Tier 1 Pro Tournament Tracker
    application.add_handler(CommandHandler("pro_start", handlers.pro_start))
    application.add_handler(CommandHandler("pro_stop", handlers.pro_stop))
    application.add_handler(CommandHandler("pro_latest", handlers.pro_latest))
    application.add_handler(CommandHandler("tournaments", handlers.list_tournaments))
    application.add_handler(CommandHandler("filter_team", handlers.filter_team))
    application.add_handler(CommandHandler("filter_tournament", handlers.filter_tournament))
    application.add_handler(CommandHandler("filters", handlers.show_filters))
    application.add_handler(CommandHandler("clear_filters", handlers.clear_filters))

    # Branch 2: Personal Tracker, Universal Lookup & Patch Meta
    application.add_handler(CommandHandler("test", handlers.personal_test))
    application.add_handler(CommandHandler("monitor", handlers.start_monitoring))
    application.add_handler(CommandHandler("stop_monitor", handlers.stop_monitoring))
    application.add_handler(CommandHandler("analyze", handlers.analyze_match))
    application.add_handler(CommandHandler("profile", handlers.player_profile))
    application.add_handler(CommandHandler("player", handlers.player_profile))
    application.add_handler(CommandHandler("meta", handlers.patch_meta))
    application.add_handler(CommandHandler("build", handlers.hero_build))

    # Bilingual ReplyKeyboard & Inline Filter callbacks
    application.add_handler(CallbackQueryHandler(handlers.handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_text))

    # Background 60s polling jobs
    application.job_queue.run_repeating(jobs.check_pro_matches, interval=Config.PRO_POLL_INTERVAL, first=15)
    application.job_queue.run_repeating(jobs.check_personal_matches, interval=Config.POLL_INTERVAL, first=20)

    await renderer.warmup()
    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)

    logger.info("D2-TB Bot started successfully.")
    stop_event = asyncio.Event()
    try:
        await stop_event.wait()
    except asyncio.CancelledError:
        pass
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        await renderer.close()
        await opendota.close()
        await stratz.close()


def main() -> None:
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
