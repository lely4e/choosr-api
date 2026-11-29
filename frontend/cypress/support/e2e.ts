// ***********************************************************
// This example support/e2e.ts is processed and
// loaded automatically before your test files.
//
// This is a great place to put global configuration and
// behavior that modifies Cypress.
//
// You can change the location of this file or turn off
// automatically serving support files with the
// 'supportFile' configuration option.
//
// You can read more here:
// https://on.cypress.io/configuration
// ***********************************************************

// Import commands.js using ES2015 syntax:
import "./commands";

// Every poll page requests /mock-status. Without this stub the request reaches
// a locally running backend, gets a 401 for the fake token and logs the test out.
beforeEach(() => {
  cy.intercept("GET", "**/mock-status", {
    statusCode: 200,
    body: { gemini: true, amazon_search: true },
  });
});
