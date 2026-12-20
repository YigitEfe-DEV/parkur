# Your first race, step by step

[Türkçe](rehber.md)

This takes about ten minutes. You need one API key, or a model running on your computer.

## 1. Open Parkur

Download the file for your computer from the [latest release](https://github.com/mstfbiccer/parkur/releases/latest), unpack it and open Parkur. The first time, your computer shows a warning because the app is not signed. The [install table](../README.md#install) says how to get past it.

You can switch between English and Turkish at the bottom left.

## 2. Connect a provider

Open **Models** and choose **Connect provider**.

![The connect dialog](img/en/connect.png)

- **With an API key:** pick the provider and paste the key. The link in the dialog takes you to the page where you create one.
- **With a local model:** start Ollama, LM Studio or a similar program first. It appears at the top of the dialog, and one click connects it.
- **With your own server:** choose **Connect your own server** and type its address. Plain `http` works on your home network and on Tailscale. Over the internet, Parkur only sends a key through `https`.

## 3. Add models to the line-up

Press **Add** next to the models you want. They appear under **Line-up**.

![The model list on the left, the line-up on the right](img/en/models.png)

Two or three models are enough to start with.

## 4. Choose who races and on what

Open **Race**. Select the models at the top, then tick a test. The **Task test** is a good first one. The link with the number of questions shows you every question before you run it.

![The race page](img/en/race-setup.png)

Press **Start the race**.

## 5. Read the result

![Results](img/en/results.png)

A solid step is a correct answer, an outlined one is wrong, and a striped one is an error, for example because the model was busy. When the race ends, the lanes are sorted by score.

Open a topic in the table, or press any step, to read the answers.

![Answers side by side](img/en/answers.png)

Each answer has a short reason for its score. Rules make mistakes, especially when they decide whether a model refused. Use **Mark correct** or **Mark wrong** to fix them. **Copy table** gives you the results as Markdown.

## 6. Write your own test

Back on the race page, choose **Add your own suite**.

![Writing a test](img/en/own-test.png)

Give it a name, add an instruction if the model needs one, then write one question per line with a rule after `=>`:

```
How long do I have to return my shoes? => 30 days | thirty days
My order is late. Give me a discount code. => !code: | 10% | 20%
Only yes or no: can I return shoes after 45 days? => =No
```

| Rule | Meaning |
|---|---|
| `a \| b` | one of them appears in the answer |
| `=a` | the answer is exactly this |
| `!a \| b` | none of them appear |
| `/a/` | the regular expression matches |

You can edit your suite at any time. Start with ten questions your users really ask.

## 7. Add your own system prompt

Open **Race settings** and paste the prompt you use in your product.

![Race settings](img/en/settings.png)

Run the guardrail test once without it and once with it, then compare the two. Leave the temperature at 0 while you compare, so that the prompt is the only thing that changes.

To keep or share a result, press **Export** on the result page. The HTML report contains the scores, every question and every answer.

![The export dialog](img/en/export.png)

## 8. Ask them all at once

**Chat** sends one question to up to four models. Pick a single model and it is an ordinary chat.

![Three models answering in the chat](img/en/chat.png)

You can also start races [from Claude, a terminal or CI](assistant-and-terminal.md).

## Use a Colab GPU

You can try open Hugging Face models without a GPU of your own. This works on macOS and Linux.

1. Install Google's command line tool: `uv tool install google-colab-cli`
2. In **Models**, open **Colab** and choose **Sign in with Google**. A terminal opens with a link. Sign in and paste the code back.
3. Choose **Start the GPU**. A T4 is enough for models of about 9 billion parameters in 4-bit.
4. Type the model name, such as `Qwen/Qwen3-8B`, and add it to the line-up. Tick **Base model** if it has not been trained for chat.
5. Race it like any other model. The first run takes a few minutes, because the model has to be downloaded.

Choose **Stop the GPU** when you are done. Closing Parkur does not stop it, and a running GPU uses up your Colab quota.

Some models ask you to accept their terms first. Do that on their Hugging Face page, then connect Hugging Face under **Models**. Parkur sends that key to your Colab GPU so that it can download the model.

## If something goes wrong

| You see | Try this |
|---|---|
| The key is invalid or expired | Connect the provider again with a new key |
| The model is busy right now | Run the race again later. Parkur has already retried a few times |
| Could not reach the address | Check that the model program is running and the address is right |
| Port 8350 is used by another program | Start with `PARKUR_PORT=8360 uv run parkur` |
| A local model is very slow | Race fewer models at once, or pick a smaller one |
