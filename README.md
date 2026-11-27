# Free Games Claimer / Phantom Claimer

*Browser-automation study with an upstream application and a separate local extension*

The project history brings together two distinct bodies of work. The JavaScript application originates from [Ralf Vogler's free-games-claimer](https://github.com/vogler/free-games-claimer). A separate Python extension, Phantom Claimer, explores interaction with an existing local browser session. Their authorship, dependencies and supported workflows must be distinguished.

## Project purpose

The local study concerns observation of a storefront workflow and the interpretation of its outcomes: an item may already be owned, an interaction may complete, or the result may remain uncertain. A successful browser action is not by itself proof that an account has received an item.

The Python extension provides discovery and browser-interaction modes. Its implementation is narrower than the set of storefront integrations represented by the upstream JavaScript application. Neither implementation is represented as an official storefront service.

## Source and attribution

- **Upstream JavaScript application:** Ralf Vogler and its contributors; see the upstream project and the existing [GNU AGPL-3.0 license](LICENSE).
- **Phantom Claimer Python extension:** credited in its source to GM_Prospect; the extension retains its existing MIT attribution.

The Git commit identity of this repository does not replace those source-level credits. The upstream application is not claimed as an original implementation by GMProspect. The licenses of previously distributed material remain applicable.

## Scope and limitations

The extension depends on an available browser session, the storefront interface and the state of the user's account. Authentication, regional availability, page changes and additional verification can interrupt a run. There is no guarantee of undetectability, absence of CAPTCHA or successful completion.

The implementation includes a discovery-only option and a dry-run option. A dry run can still navigate the authenticated browser; it is not an isolated simulation of a storefront. No account access or claim execution is offered through this public presentation.

The public repository is a project overview, not a maintained hosted service or a runnable application distribution. Upstream documentation concerns the upstream application rather than the separate Python extension.

## Publication scope

The complete local application, configuration, browser profiles, session data and operational records remain private. Attribution and the existing license document are retained for the upstream material previously distributed here; the public overview does not relicense that material or revoke its existing licenses. No private account data or measured automation-success results are presented.
