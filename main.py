import disnake
from disnake.ext import commands
import os
from dotenv import load_dotenv
import datetime
from disnake import TextInputStyle
import json

load_dotenv()
TOKEN = os.getenv("YOUR_BOT_TOKEN")
GUILD_ID = 1422544459622645792  # <-- вставь сюда ID своего сервера (int)
bot = commands.InteractionBot(intents=disnake.Intents.all())
COORDINATES = bot.get_channel(1422554083121954986)
COORDINATES_ADM = bot.get_channel(1424797674862805074)
with open("coordinates.json", "r", encoding="utf-8") as f:
    coords = json.load(f)


async def update_coordinates_embed():
    # Читаем базу
    with open("coordinates.json", "r", encoding="utf-8") as f:
        coords = json.load(f)

    # Получаем канал
    channel = bot.get_channel(1422554083121954986)  # #координаты

    # Получаем сообщение по ID (нужно сохранить его при создании)
    message_id = 1424836595630215229  # сюда вставьте ID стартового сообщения
    message = await channel.fetch_message(message_id)

    # Создаём embed
    embed = disnake.Embed(title="Координаты", color=0xfee029)
    if coords:
        for c in coords:
            embed.add_field(
                name=c["name"],
                value=f"X: {c['x']}, Y: {c['y']}, Z: {c['z']}",
                inline=False
            )
    else:
        embed.description = "Пока нет координат."

    # Редактируем сообщение
    await message.edit("")
    await message.edit(embed=embed)
    


def remove_coord(name_to_remove: str):
    # Читаем файл
    with open("coordinates.json", "r", encoding="utf-8") as f:
        coords = json.load(f)

    # Фильтруем список, исключая точку с нужным именем
    coords = [c for c in coords if c["name"].lower() != name_to_remove.lower()]

    # Сохраняем обратно
    with open("coordinates.json", "w", encoding="utf-8") as f:
        json.dump(coords, f, indent=4, ensure_ascii=False)


embed_dict = {
    "title": "Заявки на координаты",
    "description": "Вы можете подать заявку с координатами какого-либо места на территории ЕНР, и парламент рассмотрит идею добавления этой точки в данный канал",
    "color": 0xfee029,

}



class MyModal(disnake.ui.Modal):
    def __init__(self):
        components = [
            disnake.ui.TextInput(
                label="Что за место",
                placeholder="Опишите что это за место в двух словах",
                custom_id="Название",
                style=TextInputStyle.short,
                max_length=50,
            ),
            disnake.ui.TextInput(
                label="Описание",
                placeholder="Более подробное описание места (нужно только для одобрения)",
                custom_id="Описание",
                style=TextInputStyle.long,
            ),
            disnake.ui.TextInput(
                label="Координаты",
                placeholder="Координаты места в формате XYZ",
                custom_id="Координаты",
                style=TextInputStyle.short,
            ),
        ]
        super().__init__(title="Create Tag", components=components)

    async def callback(self, ctx: disnake.ModalInteraction):
        await ctx.response.send_message("✅ Ваша заявка отправлена на рассмотрение!", ephemeral=True)
        embed = disnake.Embed(title="Заявка")
        embed.set_author(name=ctx.author.name, icon_url=ctx.author.avatar)
        for key, value in ctx.text_values.items():
            embed.add_field(
                name=key.capitalize(),
                value=value[:1024],
                inline=False,
            )
        channel = bot.get_channel(1424797674862805074)
        await channel.send(embed=embed)
        await channel.send("Чтобы принять заявку, пропишите команду /add (имя) (координата X) (координата Y) (координата Z)")


@bot.slash_command(guild_ids=[GUILD_ID], description="test", default_member_permissions=disnake.Permissions(manage_messages=True))
async def tags(inter: disnake.AppCmdInter):
    """Sends a Modal to create a tag."""
    await inter.response.send_modal(modal=MyModal())


@bot.event
async def on_ready():
    print(f"✅ Бот {bot.user} запущен!")
    print("Команды в памяти:", [c.qualified_name for c in bot.slash_commands])

@bot.slash_command(guild_ids=[GUILD_ID], description="Отправляет Pong")
async def ping(inter):
    await inter.response.send_message("🏓 Pong!")
    
@bot.slash_command(guild_ids=[GUILD_ID], description="Тест", default_member_permissions=disnake.Permissions(manage_messages=True))
async def test(ctx):
    await ctx.send(embed=disnake.Embed.from_dict(embed_dict))
    

@bot.listen("on_button_click")
async def help_listener(inter: disnake.MessageInteraction):
    if inter.component.custom_id not in ["form"]:

        return
    if inter.component.custom_id == "form":
        modal = MyModal()
        await inter.response.send_modal(modal)

@bot.slash_command(guild_ids=[GUILD_ID], default_member_permissions=disnake.Permissions(manage_messages=True))
async def add(inter, name: str, x: int, y: int, z: int):
    # Добавляем координату
    with open("coordinates.json", "r", encoding="utf-8") as f:
        coords = json.load(f)
    coords.append({"name": name, "x": x, "y": y, "z": z})
    with open("coordinates.json", "w", encoding="utf-8") as f:
        json.dump(coords, f, indent=4, ensure_ascii=False)

    await inter.response.send_message(f"✅ Координата `{name}` добавлена!")

    # Обновляем embed
    await update_coordinates_embed()
    
@bot.slash_command(guild_ids=[GUILD_ID], default_member_permissions=disnake.Permissions(manage_messages=True))
async def remove(inter, name: str):
    # Чтение и фильтрация
    with open("coordinates.json", "r", encoding="utf-8") as f:
        coords = json.load(f)
    coords = [c for c in coords if c["name"].lower() != name.lower()]
    with open("coordinates.json", "w", encoding="utf-8") as f:
        json.dump(coords, f, indent=4, ensure_ascii=False)

    await inter.response.send_message(f"✅ Координата `{name}` удалена!")

    # Обновляем embed
    await update_coordinates_embed()


bot.run(TOKEN)
