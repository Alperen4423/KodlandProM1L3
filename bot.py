import discord
from discord.ext import commands
from config import token
import datetime

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(f'Giriş yapıldı: {bot.user.name}')

@bot.event
async def on_member_join(member):
    # Karşılama mesajı gönderme
    for channel in member.guild.text_channels:
        if channel.permissions_for(member.guild.me).send_messages:  # izin kontrolü
            await channel.send(f"🎉 Hoş geldiniz {member.mention}! Sunucuda keyifli vakit geçir!")
            break  # ilk uygun kanalda mesajı gönder ve çık

@bot.command()
async def start(ctx):
    """Botu başlatır ve basit bir mesaj gönderir."""
    await ctx.send("Merhaba! Ben bir sohbet yöneticisi botuyum!")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None):
    """Bir kullanıcıyı banlar. Örnek: !ban @user"""
    if member:
        if ctx.author.top_role <= member.top_role:
            await ctx.send("Eşit veya daha yüksek rütbeli bir kullanıcıyı banlamak mümkün değildir!")
        else:
            await ctx.guild.ban(member)
            await ctx.send(f"Kullanıcı {member.name} banlandı")
    else:
        await ctx.send("Bu komut banlamak istediğiniz kullanıcıyı işaret etmelidir. Örneğin: `!ban @user`")

@bot.command()
async def help(ctx):
    """Botun komutlarını listeler."""
    embed = discord.Embed(
        title="📖 Yardım Menüsü",
        description="Kullanabileceğiniz komutlar:",
        color=discord.Color.blue()
    )
    embed.add_field(name="!start", value="Botu başlatır ve selamlama mesajı gönderir.", inline=False)
    embed.add_field(name="!ban @kullanıcı", value="Seçilen kullanıcıyı banlar.", inline=False)
    embed.add_field(name="Otomatik Ban", value="Eğer biri `https://` içeren link gönderirse, bot otomatik banlar.", inline=False)
    embed.add_field(name="Karşılama Mesajı", value="Yeni kullanıcılar sunucuya katıldığında otomatik mesaj gönderilir.", inline=False)
    embed.set_footer(text="Bot yöneticiniz tarafından geliştirildi 🚀")

    await ctx.send(embed=embed)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if "https://" in message.content:
        try:
            user_info = f"""
Banlanan Kullanıcı: {message.author}
Kullanıcı ID: {message.author.id}
Sunucu: {message.guild.name}
Mesaj: {message.content}
Tarih: {datetime.datetime.now()}
-----------------------------
"""
            with open("banned_users.log", "a", encoding="utf-8") as f:
                f.write(user_info)

            await message.author.ban(reason="Reklam/Link paylaşımı")
            await message.channel.send(f"{message.author} banlandı, link paylaştığı için!")
        except Exception as e:
            await message.channel.send(f"Banlanamadı: {e}")

    await bot.process_commands(message)

bot.run(token)
