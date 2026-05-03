import asyncio
import sys
import os
import json

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import TELEGRAM_BOT_TOKEN
from parser import parse_items
from zepto import run_zepto_automation

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"🛒 Zepto Bot Ready!\n\nYour Chat ID: `{chat_id}`\n\nJust send me your item list like:\n'2kg onions, amul butter, 3 maggi packets'",
        parse_mode="Markdown"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    
    await update.message.reply_text("🔍 Parsing your list...")
    
    try:
        items = parse_items(user_message)
        
        formatted = "\n".join([f"• {item['quantity']}x {item['name']}" for item in items])
        
        await update.message.reply_text(
            f"✅ Got these items:\n\n{formatted}\n\nReply *yes* to start adding to Zepto cart or *no* to cancel.",
            parse_mode="Markdown"
        )
        
        context.user_data["pending_items"] = items
        context.user_data["awaiting_confirmation"] = True
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error parsing items: {str(e)}")

async def handle_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = update.message.text.lower().strip()
    
    # Handle "order" trigger after cart screenshot
    if reply == "order" and context.user_data.get("cart_ready"):
        context.user_data["cart_ready"] = False
        await update.message.reply_text("🚀 Placing order with COD... Give me a moment!")
        
        try:
            from zepto import place_order_cod
            items = context.user_data.get("last_items", [])
            result = await place_order_cod(items)
            
            if result["success"]:
                await update.message.reply_text("✅ Order placed successfully! Check Zepto app for confirmation! 🎉")
            else:
                await update.message.reply_text(f"❌ Order failed: {result['message']}")
            
            # Send final screenshot
            if result["screenshot"] and os.path.exists(result["screenshot"]):
                await context.bot.send_photo(
                    chat_id=update.effective_chat.id,
                    photo=open(result["screenshot"], "rb"),
                    caption="📸 Order confirmation screenshot"
                )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
        return
    
    if not context.user_data.get("awaiting_confirmation"):
        await handle_message(update, context)
        return
    
    if reply == "yes":
        items = context.user_data.get("pending_items", [])
        context.user_data["awaiting_confirmation"] = False
        context.user_data["last_items"] = items  # Save for order trigger
        
        await update.message.reply_text("🚀 Starting Zepto automation... Browser will open on your PC!")
        
        try:
            from zepto import run_zepto_automation
            result = await run_zepto_automation(items)
            
            if result["success"]:
                added = "\n".join([f"✅ {i}" for i in result["added_items"]])
                failed = "\n".join([f"❌ {i}" for i in result["failed_items"]])
                
                msg = f"🛒 Cart Ready!\n\n{added}"
                if failed:
                    msg += f"\n\nFailed to add:\n{failed}"
                
                await update.message.reply_text(msg)
                
                # Send cart screenshot
                screenshot_path = result.get("cart_screenshot")
                if screenshot_path and os.path.exists(screenshot_path):
                    await context.bot.send_photo(
                        chat_id=update.effective_chat.id,
                        photo=open(screenshot_path, "rb"),
                        caption="👆 Your cart! Reply *order* to place with COD or *no* to cancel!",
                        parse_mode="Markdown"
                    )
                    context.user_data["cart_ready"] = True  # Enable order trigger
            else:
                await update.message.reply_text("❌ Automation failed. Try again!")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    elif reply == "no":
        context.user_data["awaiting_confirmation"] = False
        context.user_data["pending_items"] = []
        context.user_data["cart_ready"] = False
        await update.message.reply_text("❌ Order cancelled. Send a new list anytime!")
    
    else:
        await handle_message(update, context)
def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_confirmation))
    
    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()