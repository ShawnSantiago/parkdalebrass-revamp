// D-74: assets/pb-product.js swaps the product form and the "Email me when in stock" panel (snippets/pb-notify.liquid).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../assets/pb-product.js'), 'utf8');

// A product-info with a product form, a submit button and (optionally) the notify wrapper and panel.
function mount({ wrapper = true, panel = true, open = false, unavailable = 'Coming soon' } = {}) {
  let Component;
  const context = {
    customElements: { get: () => undefined, define: (name, klass) => { Component = klass; } },
    HTMLElement: class {},
    HTMLInputElement: class {},
    subscribe: () => () => {},
    PUB_SUB_EVENTS: {},
    queueMicrotask: (callback) => callback(),
  };
  vm.runInNewContext(source, context);

  const label = { textContent: 'Sold out' };
  const button = {
    disabled: true,
    attributes: new Set(),
    hasAttribute(name) { return this.attributes.has(name); },
    querySelector: () => label,
  };
  const form = { hidden: open };
  const notifyPanel = panel ? { hidden: !open } : null;
  const status = { textContent: '' };
  const productInfo = {
    dataset: { section: 'main' },
    querySelector(selector) {
      if (selector === 'product-form') return form;
      if (selector === '[data-pb-notify]') return wrapper ? {} : null;
      if (selector === '[data-pb-notify-panel]') return notifyPanel;
      if (selector === '[id="ProductSubmitButton-main"]') return button;
      if (selector === '[id="PbProductStatus-main"]') return status;
      return null;
    },
  };

  const state = new Component();
  state.productInfo = productInfo;
  state.dataset = { unavailable, notifyStatus: "This option isn't in stock." };
  // The section HTML Dawn fetched for the new variant: the server hides the product form when the panel shows.
  const fetched = (formHidden) => ({
    querySelector: (selector) =>
      selector === 'product-info product-form' ? { hasAttribute: () => formHidden } : null,
  });
  return { state, form, notifyPanel, status, button, label, fetched };
}

test('an unavailable variant hides the product form and shows the panel, and says so once', () => {
  const { state, form, notifyPanel, status, fetched } = mount();
  state.syncNotify(fetched(true));
  assert.equal(form.hidden, true);
  assert.equal(notifyPanel.hidden, false);
  assert.equal(status.textContent, "This option isn't in stock.");

  // Another unavailable variant: nothing is replaced, and the status line isn't repeated.
  status.textContent = '';
  state.syncNotify(fetched(true));
  assert.equal(notifyPanel.hidden, false);
  assert.equal(status.textContent, '');
});

test('an available variant shows the product form and hides the panel', () => {
  const { state, form, notifyPanel, status, fetched } = mount({ open: true });
  state.syncNotify(fetched(false));
  assert.equal(form.hidden, false);
  assert.equal(notifyPanel.hidden, true);
  assert.equal(status.textContent, '');
});

test('the status line keeps a message that is already there', () => {
  const { state, status, fetched } = mount();
  status.textContent = "M isn't available in Chrome. Showing L.";
  state.syncNotify(fetched(true));
  assert.equal(status.textContent, "M isn't available in Chrome. Showing L.");
});

test('after a sign-up the panel is gone but the product form still follows the variant', () => {
  const { state, form, fetched } = mount({ panel: false, open: true });
  state.syncNotify(fetched(false));
  assert.equal(form.hidden, false);
  state.syncNotify(fetched(true));
  assert.equal(form.hidden, true);
});

test('with the notify option off, the product form is never hidden', () => {
  const { state, form } = mount({ wrapper: false, panel: false });
  assert.equal(state.setNotify(true), false);
  assert.equal(form.hidden, false);
});

test('a prelaunch piece never shows "Sold out" on its disabled button', () => {
  const { state, label, button } = mount();
  state.labelUnavailable();
  assert.equal(label.textContent, 'Coming soon');

  // "Select a size" keeps its own label.
  label.textContent = 'Select a size';
  button.attributes.add('data-pb-select-size');
  state.labelUnavailable();
  assert.equal(label.textContent, 'Select a size');
});
