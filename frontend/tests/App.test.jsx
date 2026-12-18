import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';
import App from '../src/App.jsx';
import { installFakeBackend, makeSession } from './fakeBackend.js';

async function openApp() {
  render(<App />);
  await screen.findByRole('navigation', { name: 'Chats' });
  return userEvent.setup();
}
const chats = () => within(screen.getByRole('navigation', { name: 'Chats' }));
const messageBox = () => screen.getByRole('textbox', { name: 'Message' });
const fail = (status, message, extra) => () => {
  throw { status, message, ...extra };
};

test('the first message creates a chat and shows the reply as Markdown', async () => {
  installFakeBackend({ reply: () => 'It is **42**' });
  const user = await openApp();
  await user.type(messageBox(), 'Question{Enter}');
  expect((await screen.findByText('42')).tagName).toBe('STRONG');
  expect(await chats().findByRole('link', { name: 'Question' })).toHaveAttribute('aria-current', 'page');
  expect(screen.getByText('15 tokens')).toBeInTheDocument();
  expect(messageBox()).toHaveValue('');
});

test('the message and a waiting state show until the reply arrives', async () => {
  let finish;
  installFakeBackend({ reply: () => new Promise((resolve) => (finish = resolve)) });
  const user = await openApp();
  await user.type(messageBox(), 'Slow{Enter}');
  expect(await screen.findByText(/working on it/)).toBeInTheDocument();
  expect(screen.getByRole('article', { name: 'You' })).toHaveTextContent('Slow');
  await user.type(messageBox(), 'Next');
  expect(screen.getByRole('button', { name: 'Send' })).toBeDisabled();
  await waitFor(() => expect(finish).toBeDefined());
  finish('Done');
  expect(await screen.findByText('Done')).toBeInTheDocument();
  expect(screen.queryByText(/working on it/)).not.toBeInTheDocument();
  expect(messageBox()).toHaveValue('Next');
});

test('Shift+Enter adds a line and blank messages are not sent', async () => {
  const backend = installFakeBackend();
  const user = await openApp();
  await user.type(messageBox(), '  {Enter}');
  await user.type(messageBox(), 'a{Shift>}{Enter}{/Shift}b');
  expect(messageBox()).toHaveValue('  a\nb');
  expect(backend.sessions).toHaveLength(0);
});

test('a failed reply keeps the message and can be retried', async () => {
  const backend = installFakeBackend({ reply: fail(503, 'OpenAI is limiting requests.') });
  const user = await openApp();
  await user.type(messageBox(), 'Hello{Enter}');
  expect(await screen.findByText('OpenAI is limiting requests.')).toBeInTheDocument();
  expect(screen.getAllByRole('article', { name: 'You' })).toHaveLength(1);

  backend.reply = () => 'Recovered';
  await user.click(screen.getByRole('button', { name: 'Try again' }));
  expect(await screen.findByText('Recovered')).toBeInTheDocument();
  expect(screen.queryByText('OpenAI is limiting requests.')).not.toBeInTheDocument();
});

test('a message the server did not save goes back into the box', async () => {
  installFakeBackend({ reply: fail(409, 'Wait for the current reply.', { unsaved: true }) });
  const user = await openApp();
  await user.type(messageBox(), 'Keep me{Enter}');
  expect(await screen.findByText('Wait for the current reply.')).toBeInTheDocument();
  await waitFor(() => expect(messageBox()).toHaveValue('Keep me'));
});

test('tool calls show their input, result and failure', async () => {
  installFakeBackend({
    reply: (_, session, question) => {
      const call = { session_id: session.id, message_id: question.id, name: 'calculator', duration_ms: 4, created_at: '2026-01-01T10:00:00Z' };
      session.tool_calls.push(
        { ...call, id: 1, arguments: { expression: '6 * 7' }, result: '42', is_error: false },
        { ...call, id: 2, arguments: { expression: '1 / 0' }, result: 'Cannot divide by zero', is_error: true },
      );
      return 'Finished';
    },
  });
  const user = await openApp();
  await user.type(messageBox(), 'Use tools{Enter}');
  await screen.findByText('Finished');
  expect(screen.getByText('ran in 4 ms')).toBeInTheDocument();
  expect(screen.getByText('failed in 4 ms')).toBeInTheDocument();

  await user.click(screen.getByRole('link', { name: 'Tool activity' }));
  expect(await screen.findByText('Does arithmetic.')).toBeInTheDocument();
  expect(screen.getByText(/6 \* 7/)).toBeInTheDocument();
  expect(screen.getByText('Cannot divide by zero')).toBeInTheDocument();
});

test('chats can be switched, renamed and deleted', async () => {
  const first = makeSession('a', 'Alpha');
  first.messages.push({ id: 90, role: 'assistant', content: 'From alpha', error: null });
  installFakeBackend({ sessions: [first, makeSession('b', 'Beta')] });
  const user = await openApp();
  await user.click(chats().getByRole('link', { name: 'Alpha' }));
  expect(await screen.findByText('From alpha')).toBeInTheDocument();

  await user.click(screen.getByRole('button', { name: 'Rename Alpha' }));
  const name = screen.getByRole('textbox', { name: 'Chat name' });
  await user.clear(name);
  await user.type(name, 'Gamma{Enter}');
  expect(await chats().findByRole('link', { name: 'Gamma' })).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: 'Gamma' })).toBeInTheDocument();

  await user.click(screen.getByRole('button', { name: 'Delete Gamma' }));
  await user.click(screen.getByRole('button', { name: 'Delete' }));
  await waitFor(() => expect(chats().queryByRole('link', { name: 'Gamma' })).not.toBeInTheDocument());
  expect(chats().getByRole('link', { name: 'Beta' })).toBeInTheDocument();
  expect(await screen.findByText('What can I help with?')).toBeInTheDocument();
});

test('the usage page shows the totals from the server', async () => {
  installFakeBackend({ sessions: [makeSession('a', 'Alpha')] });
  const user = await openApp();
  await user.click(screen.getByRole('link', { name: 'Usage' }));
  expect(await screen.findByText((1500).toLocaleString())).toBeInTheDocument();
  expect(within(screen.getByRole('table')).getByRole('link', { name: 'Alpha' })).toBeInTheDocument();
  expect(screen.getByText(/40 tokens from deleted chats/)).toBeInTheDocument();
});

test('an unknown chat link shows an error', async () => {
  installFakeBackend();
  window.location.hash = '/chat/missing';
  await openApp();
  expect(await screen.findByText('This chat does not exist.')).toBeInTheDocument();
});

test('the app can recover when the server is down at first', async () => {
  const backend = installFakeBackend();
  backend.down = true;
  render(<App />);
  expect(await screen.findByText(/Could not reach the MiniAgent server/)).toBeInTheDocument();
  backend.down = false;
  await userEvent.click(screen.getByRole('button', { name: 'Try again' }));
  expect(await screen.findByRole('navigation', { name: 'Chats' })).toBeInTheDocument();
});
