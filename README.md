# bbb-slides
Твой преподаватель очень злой и не скидывает презентации? Тогда мы идем к вам!

---

Создаем `.env` пространство

```shell
pyenv virtualenv 3.12.7 bbb
```

Если оно автоматом не активировалось, то делаем:

```shell
pyenv activate bbb
```

Теперь самое сложное, необходимо скопировать URL до одного файла.

<details>

<summary>1 Способ</summary>

Пока самый простой способ.

Нужно нажать `F12`. Зайти во вкладку `Network` и вбить в поиск `presentation` и ждать, когда преподаватель переключит страницу, либо 
оно уже будет у вас загружено. У вас будет список файлов. Нам нужно скопировать только один URL этого файла.

Допустим мы скопировали такую строку 

```shell
 "https://bbb02.tversu.ru/bigbluebutton/presentation/<unic_id_1>/<unic-id_2>/<unic-id_3>/svg/22"
```

В зависимости от лекции, значения `<unic_id_1>`,`<unic-id_2>` и `<unic-id_3>` будут всегда уникальными.


</details>

<details>

<summary>2 Способ</summary>

coming soon!

</details>

## Пример

```shell
python3 bbb_download_simple_pdf_t1.py \
  --base "https://bbb02.tversu.ru/bigbluebutton/presentation/<unic_id_1>/<unic-id_2>/<unic-id_3>/svg/20" \
  -o slides --pdf
```

Параметры:

`--base` - указываем один URL до конкретного файла, можно без цифры в конце. Проверено только с цифрой.

`-o` slides - папку в которую сохранятся все слайды.

`--pdf` - сохранить все слайды в pdf файл вместе со слайдами. 