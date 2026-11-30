# Control de acceso institucional municipal

El acceso al endpoint `GET /api/municipality/metrics` requiere una sesión verificada y una fila activa en `public.municipality_admins`.

## Alta y baja de administradores

La tabla `municipality_admins` es una lista de autorizaciones operativas administrada por Alpha Digital. El municipio indicado durante el registro del usuario (`auth.users.raw_user_meta_data`) no concede permisos y no debe usarse como fuente de autorización.

Después de aplicar la migración `002_municipality_admins.sql`, Alpha Digital puede habilitar un administrador desde Supabase SQL Editor con una operación controlada:

```sql
insert into public.municipality_admins (user_id, municipality, granted_by)
values ('UUID_DE_AUTH_USERS', 'San Salvador de Jujuy', 'Alpha Digital');
```

Para revocar acceso:

```sql
update public.municipality_admins
set active = false
where user_id = 'UUID_DE_AUTH_USERS'
  and active = true;
```

La base impide más de cinco administradores activos por municipio. La tabla no es accesible para los roles `anon` ni `authenticated`; la API consulta mediante el cliente de servicio privado del backend.

## Importante sobre las métricas

Los campos de municipio enviados por el propio usuario en sus metadatos no son una prueba de residencia ni de pertenencia institucional. Los registros históricos asociados a esos campos pueden contener asignaciones no verificadas. Antes de utilizarlos para decisiones públicas, se necesita un proceso separado de validación de pertenencia territorial. Esta migración protege el panel y su autorización; no certifica retroactivamente la calidad de los datos históricos.

## Validación de pertenencia comunitaria

Los eventos de análisis y simulación solo se atribuyen a un municipio cuando la cuenta tiene una fila activa en `public.municipality_memberships`. El campo `municipality` del registro público y los metadatos editables de Supabase Auth nunca se usan como prueba.

La validación inicial también es manual y corresponde a Alpha Digital. Para habilitar una cuenta verificada:

```sql
insert into public.municipality_memberships (user_id, municipality, verified_by)
values ('UUID_DE_AUTH_USERS', 'San Salvador de Jujuy', 'Alpha Digital');
```

Para retirar esa atribución:

```sql
update public.municipality_memberships
set active = false
where user_id = 'UUID_DE_AUTH_USERS'
  and active = true;
```

Las cuentas sin pertenencia validada siguen pudiendo utilizar las funciones públicas, pero sus eventos no se atribuyen a un municipio. Los datos históricos cargados antes de esta protección no se consideran verificados automáticamente.
