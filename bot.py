import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextType

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TokenVerificationBot:
    def __init__(self):
        self.token = os.getenv('8154431381:AAFlDWDAr_cid2FNAptG_jLAq17WSubOzRw')
        self.verify_url = "https://lyftrffsiqtyhvlteqfc.supabase.co/functions/v1/verify-token"
        
        if not self.token:
            logger.error("❌ BOT_TOKEN environment variable is not set!")
            raise ValueError("BOT_TOKEN is required")
    
    async def start(self, update: Update, context: ContextType.DEFAULT_TYPE):
        """Handle /start command"""
        user_name = update.effective_user.first_name
        
        welcome_text = f"""
🤖 **Welcome to Token Verification Bot, {user_name}!** 

🔐 **How to verify tokens:**
Use the command: `/verify YOUR_TOKEN_HERE`

📋 **Example:**
`/verify abc123xyz`
`/verify DT-A1B2-C3D4-E5F6`

🛠 **Available Commands:**
`/start` - Show this welcome message
`/verify <token>` - Verify your token
`/help` - Show help information

✅ **Get started by verifying your token!**
        """
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
    
    async def verify(self, update: Update, context: ContextType.DEFAULT_TYPE):
        """Handle /verify command with token"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        # Check if token is provided
        if not context.args:
            await update.message.reply_text(
                "❌ **Please provide a token!**\n\n"
                "**Usage:** `/verify YOUR_TOKEN_HERE`\n"
                "**Example:** `/verify abc123xyz`",
                parse_mode='Markdown'
            )
            return
        
        token = context.args[0].strip()
        
        if not token:
            await update.message.reply_text(
                "❌ **Invalid token!** Please provide a valid token."
            )
            return
        
        logger.info(f"🔍 User {user_id} ({user_name}) verifying token: {token}")
        
        # Show verifying message
        verifying_msg = await update.message.reply_text(
            f"🔍 **Verifying token...**\n\n"
            f"**Token:** `{token}`\n"
            f"**User:** {user_name}",
            parse_mode='Markdown'
        )
        
        try:
            # Call the Supabase verification function
            response = self.verify_token(token)
            
            if response.get('success'):
                # Token is valid
                await verifying_msg.edit_text(
                    f"✅ **Token Verified Successfully!** 🎉\n\n"
                    f"**Token:** `{token}`\n"
                    f"**User:** {user_name}\n"
                    f"**Status:** ✅ Valid\n"
                    f"**Message:** {response.get('message', 'Token is valid')}",
                    parse_mode='Markdown'
                )
                logger.info(f"✅ Token verified successfully for user {user_id}")
                
            else:
                # Token is invalid or error
                error_msg = response.get('error', 'Unknown error occurred')
                await verifying_msg.edit_text(
                    f"❌ **Token Verification Failed!**\n\n"
                    f"**Token:** `{token}`\n"
                    f"**User:** {user_name}\n"
                    f"**Status:** ❌ Invalid\n"
                    f"**Error:** {error_msg}",
                    parse_mode='Markdown'
                )
                logger.warning(f"❌ Token verification failed for user {user_id}: {error_msg}")
                
        except Exception as e:
            # Handle API errors
            error_text = f"🚨 **API Error!**\n\nCould not connect to verification service. Please try again later.\n\n**Error:** {str(e)}"
            await verifying_msg.edit_text(error_text, parse_mode='Markdown')
            logger.error(f"🚨 API error for user {user_id}: {e}")
    
    def verify_token(self, token):
        """Call Supabase function to verify token"""
        try:
            url = f"{self.verify_url}?token={token}"
            
            response = requests.get(
                url,
                timeout=10,  # 10 second timeout
                headers={
                    'User-Agent': 'TelegramTokenBot/1.0',
                    'Accept': 'application/json'
                }
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    'success': False,
                    'error': f'API returned status code: {response.status_code}'
                }
                
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'error': 'Verification service timeout'
            }
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'error': 'Cannot connect to verification service'
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Network error: {str(e)}'
            }
        except ValueError as e:
            return {
                'success': False,
                'error': f'Invalid response from server: {str(e)}'
            }
    
    async def help_command(self, update: Update, context: ContextType.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🛠 **Token Verification Bot Help**

🔐 **Verification Commands:**
`/verify <token>` - Verify your token
Example: `/verify abc123xyz`

📋 **Other Commands:**
`/start` - Show welcome message
`/help` - Show this help message

🔍 **How it works:**
1. Get your token from the game/website
2. Use `/verify YOUR_TOKEN` in this bot
3. Bot checks with verification API
4. Get instant results: ✅ Valid or ❌ Invalid

❓ **Need help?** Contact support if you have issues.
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    def run(self):
        """Start the bot"""
        try:
            # Create application
            application = Application.builder().token(self.token).build()
            
            # Add handlers
            application.add_handler(CommandHandler("start", self.start))
            application.add_handler(CommandHandler("verify", self.verify))
            application.add_handler(CommandHandler("help", self.help_command))
            
            # Start the bot
            logger.info("🤖 Token Verification Bot is starting...")
            print("🎉 Bot is running successfully!")
            print("🔗 Verification URL:", self.verify_url)
            print("👤 Bot is now listening for messages...")
            
            application.run_polling()
            
        except Exception as e:
            logger.error(f"❌ Failed to start bot: {e}")
            print(f"❌ Bot startup failed: {e}")

if __name__ == '__main__':
    bot = TokenVerificationBot()
    bot.run()
