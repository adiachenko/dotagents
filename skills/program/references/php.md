# PHP

Project guidance and tooling override the rules below. Existing code overrides the language style defaults only when it follows a uniform project convention.

- Do not declare a PHP class `final` unless it was already `final` before the edit.
- Use `readonly` only where preventing reassignment is a design requirement.
- Call global PHP functions directly; do not import them with `use function`.
- Inline single-use locals when the resulting expression remains clear.
- Add type declarations wherever compatible with PHP and framework contracts and conventions.
- Treat acronyms as words (`HttpClient`, not `HTTPClient`) unless relevant comparable identifiers consistently use different casing.
- Prefer string interpolation to `sprintf()` and concatenation. Omit braces around interpolated variables unless required.

## Laravel

Existing code overrides the Laravel style and structural defaults below only when it follows a uniform project convention.

### Configuration

- Treat configuration as trusted application input. Add validation only when supported behavior requires it, rather than merely to fail earlier or produce a friendlier error.
- Access configuration where it is interpreted, with explicit defaults. Avoid wrappers that only relay values.
- Use Laravel-style section comments only when a top-level group needs a heading or explanation. Document behavior or constraints that are not evident from the keys and defaults.
- Use inline `env()` calls for common deployment-specific values, with defaults when safe and meaningful. Leave uncommon opt-in values at literal defaults so applications choose how to source them.
- Make every published configuration setting's effective default explicit where it is declared. Express inherited environment defaults as complete nested `env()` fallback chains ending in a literal value.
- For complex configuration blocks, follow how similar Laravel framework or first-party package components read and interpret their configuration.

### HTTP

- Route requests through controllers rather than inline route callbacks.
- Express form request validation rules as arrays rather than pipe-delimited strings.

### Database

- Use Eloquent by default. Fall back to the query builder or raw SQL only when Eloquent cannot express the query cleanly.
- Let Eloquent infer table names by convention unless there is strong reason to be explicit.
- Prefer query methods on the Eloquent model over repositories that only wrap model calls.
- Define a morph map for every polymorphic Eloquent association in a service provider's `boot()` method.
- Follow the project's existing mass-assignment strategy, whether it uses `Model::unguard()`, `$guarded = []`, or a `$fillable` allowlist.
- Regardless of strategy, pass only validated data or explicitly selected attributes to mass-assignment methods.
- Seed only initial data required for the application to function; keep appending, upserting, and complex logic out of seeders.

### Database Migrations

In applications, define only the `up` method and omit `down`, including default scaffolding. In public packages, include `down` so consumers can roll back migrations.

Migrations are for schema changes only. Simple data changes tied to a schema change are acceptable, including adjustments for new columns or formats. Never seed application data or run business logic in migrations. Use dedicated one-off console commands.

#### Foreign Key Delete Policy

Give every foreign key an explicit `nullOnDelete()`, `cascadeOnDelete()`, or `restrictOnDelete()` policy.

- **Many-to-Many Relationships.** Use `cascadeOnDelete()` for pivot-table foreign keys.
- **Owned Children.** Use `cascadeOnDelete()` when the child is inseparable from its parent and has no independent meaning.
- **Optional References.** Use `nullOnDelete()` for nullable descriptive, attribution, or non-owning references. Treat this as the default for `*_by`, `assigned_to`, `owner_id`, `parent_id`, and `last_*_id` columns.
- **Business-Critical or Historical Records.** Use `restrictOnDelete()` or soft deletes for business-critical or historical data (such as financial or audit records).
- **Shared or Polymorphic Resources.** Never cascade deletion through a resource referenced by multiple parents.
- **Tie-Breaker.** Cascade owned data, null non-owning references, and restrict deletion only for a clear business reason.

### Collections

- Favor Laravel collection methods when they are at least as clear as the equivalent loop.

### Exceptions

- Let exceptions bubble to the framework or host-application boundary unless the current boundary meaningfully changes behavior through recovery, rollback, retry, fallback, or translation.
- Do not group failures under a shared type unless callers can handle them the same way or distinguish them by concrete type or explicit data. Do not use exception messages for control flow.
- Leave lower-level exceptions untranslated unless the current boundary owns a more stable failure contract. When translating, preserve the original exception as the cause.
- Let exceptions from caller-supplied callbacks and delegated application work propagate unchanged unless the current boundary owns their recovery semantics.
- Choose an exception's base class according to the catch boundary callers need, preferring the closest suitable SPL or framework exception.
- Let domain exception classes own their meaningful messages. Use named constructors when they clarify distinct failure cases.
- In a package, make every package-defined exception implement a shared marker interface so callers have one package-wide catch boundary regardless of base class.

### Class Conventions

Apply these defaults when introducing a class or intentionally changing its purpose, structure, or name.

- **Controllers.** Use invokable controllers named `VerbNounController`, such as `StorePostController`. Avoid noun-first names such as `PostController`.
- **Events.** Tense conveys timing. Use progressive before (`RequestSending`) and past tense after (`Registered`).
- **Facades.** Use singular nouns without a suffix, such as `Inventory` or `Geocoder`.
- **Jobs.** Use an action followed by the `Job` suffix, such as `CreateUserJob` or `PerformDatabaseCleanupJob`.
- **Listeners.** Use an action followed by the `Listener` suffix, such as `SendInvitationMailListener`.
- **Mailables.** Use a noun followed by the `Mail` suffix, such as `OrderConfirmationMail`.
- **Notifications.** Use past tense followed by the `Notification` suffix, such as `EmployeeAccountCreatedNotification`.
- **Commands.** Mirror the Artisan signature using kebab case for multiple words: `app:inventory:flush-records` → `Inventory\FlushRecordsCommand` for application commands, and `package:flush-records` → `FlushRecordsCommand` for package commands.
