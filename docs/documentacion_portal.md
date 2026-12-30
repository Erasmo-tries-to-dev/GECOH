# Documentación Técnica de Componentes Frontend

Este documento detalla la arquitectura y el API de los componentes Vue 3 desarrollados para el portal GECOH. Está orientado a desarrolladores que necesiten entender, utilizar o extender estos componentes.

## Índice de Componentes

-   **Autenticación**
    -   [`ContinueWithGoogle`](#continuewithgoogle)
-   **Comunes y UI**
    -   [`ConfirmModal`](#confirmmodal)
    -   [`RatingBubble`](#ratingbubble)
    -   [`StarRating`](#starrating)
-   **Layout**
    -   [`Header`](#header)
    -   [`SearchBar`](#searchbar)
-   **Reseñas (Reviews)**
    -   [`CreateReviewModal`](#createreviewmodal)
    -   [`EditReviewModal`](#editreviewmodal)
    -   [`ReviewList`](#reviewlist)
    -   [`UserOwnReview`](#userownreview)
-   **Sitios (Sites)**
    -   [`FilterDisplay`](#filterdisplay)
    -   [`ListSites`](#listsites)
    -   [`SiteCard`](#sitecard)
    -   [`SiteMap`](#sitemap)
-   **Usuario (User)**
    -   [`UserFavorites`](#userfavorites)
    -   [`UserProfileCard`](#userprofilecard)
    -   [`UserReviewsTabs`](#userreviewstabs)
-   **Esqueletos (Skeletons)**
    -   [`FilteredSitesSkeleton`](#filteredsitesskeleton)
    -   [`SiteCardSkeleton`](#sitecardskeleton)

---

## Autenticación

### `ContinueWithGoogle`

-   **Resumen**: Muestra un diálogo modal para que los usuarios inicien sesión con su cuenta de Google.
-   **Contexto Visual**: Un diálogo modal centrado con un fondo oscuro y desenfocado (`backdrop-blur-sm`). Contiene un botón prominente de "Continuar con Google".

#### Ejemplo de Uso

```vue
<template>
  <button @click="showLogin = true">Iniciar Sesión</button>
  <ContinueWithGoogle
    :show="showLogin"
    redirect-url="https://misitio.com/perfil"
    message="Al continuar, aceptas nuestros términos de servicio."
    @cancel="showLogin = false"
  />
</template>

<script setup>
import { ref } from 'vue';
import ContinueWithGoogle from '@/components/auth/ContinueWithGoogle.vue';

const showLogin = ref(false);
</script>
```

#### Referencia del API

**Props**

| Nombre        | Tipo      | Requerido | Default | Descripción                                                                                    |
| :------------ | :-------- | :-------- | :------ | :--------------------------------------------------------------------------------------------- |
| `redirectUrl` | `String`  | `true`    | `N/A`   | La URL a la que el backend debe redirigir al usuario después de una autenticación exitosa.       |
| `show`        | `Boolean` | `false`   | `true`  | Controla la visibilidad del modal.                                                             |
| `message`     | `String`  | `false`   | `""`    | Un mensaje opcional que se muestra debajo del botón de login.                                  |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                                             |
| :---------------- | :-------------- | :------------------------------------------------------------------------------------------------------ |
| `authenticated`   | `undefined`     | **(No implementado)** Se emitiría si el login se completara en el frontend. Actualmente, el componente redirige. |
| `cancel`          | `undefined`     | Se dispara cuando el usuario hace clic en el botón "Cancelar" o fuera del área del modal.               |

#### Diseño y Temas

-   El componente utiliza clases de Tailwind CSS para su estilo y es totalmente responsive.
-   La transición de entrada/salida se gestiona con las clases `transition` de Vue y utilidades de opacidad de Tailwind.

---

## Comunes y UI

### `ConfirmModal`

-   **Resumen**: Un diálogo modal genérico para solicitar confirmación del usuario antes de realizar una acción destructiva o importante.
-   **Contexto Visual**: Un modal centrado con fondo desenfocado. Presenta un título, un mensaje y dos botones: "Confirmar" (con estilo destructivo/rojo) y "Cancelar".

#### Ejemplo de Uso

```vue
<template>
  <button @click="showConfirm = true">Eliminar Item</button>
  <ConfirmModal
    :show="showConfirm"
    title="¿Eliminar permanentemente?"
    message="Esta acción no se puede deshacer. Todos los datos asociados se perderán."
    confirm-text="Sí, eliminar"
    cancel-text="No, conservar"
    @confirm="handleDelete"
    @cancel="showConfirm = false"
  />
</template>

<script setup>
import { ref } from 'vue';
import ConfirmModal from '@/components/common/ConfirmModal.vue';

const showConfirm = ref(false);

const handleDelete = () => {
  console.log('Item eliminado');
  showConfirm.value = false;
};
</script>
```

#### Referencia del API

**Props**

| Nombre        | Tipo      | Requerido | Default               | Descripción                                                                    |
| :------------ | :-------- | :-------- | :-------------------- | :----------------------------------------------------------------------------- |
| `show`        | `Boolean` | `true`    | `N/A`                 | Controla la visibilidad del modal.                                             |
| `title`       | `String`  | `false`   | `"Confirmar acción"`  | El título principal del modal.                                                 |
| `message`     | `String`  | `false`   | `"¿Estás seguro?"`    | El mensaje descriptivo que detalla la acción. Soporta saltos de línea (`\n`). |
| `confirmText` | `String`  | `false`   | `"Confirmar"`         | El texto para el botón de confirmación.                                        |
| `cancelText`  | `String`  | `false`   | `"Cancelar"`          | El texto para el botón de cancelación.                                         |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                              |
| :---------------- | :-------------- | :----------------------------------------------------------------------- |
| `confirm`         | `undefined`     | Se dispara cuando el usuario hace clic en el botón de confirmación.      |
| `cancel`          | `undefined`     | Se dispara cuando el usuario hace clic en el botón de cancelación.       |

#### Diseño y Temas

-   Estilizado con Tailwind CSS. El botón de confirmación tiene un color rojo (`bg-red-600`) para denotar una acción peligrosa.
-   La animación de entrada/salida utiliza una combinación de opacidad y escala (`scale-95`) para un efecto de "zoom".

### `RatingBubble`

-   **Resumen**: Un pequeño componente visual que muestra una calificación numérica junto a un ícono de estrella.
-   **Contexto Visual**: Un ícono de estrella de color ámbar seguido de un número (ej: "★ 4.5"). Diseñado para ser compacto e insertado en otros componentes.

#### Ejemplo de Uso

```vue
<template>
  <div class="flex items-center gap-4">
    <span>Calificación del Producto:</span>
    <RatingBubble rating="4.89" />
  </div>
</template>

<script setup>
import RatingBubble from '@/components/common/RatingBubble.vue';
</script>
```

#### Referencia del API

**Props**

| Nombre   | Tipo               | Requerido | Default | Descripción                                                                                    |
| :------- | :----------------- | :-------- | :------ | :--------------------------------------------------------------------------------------------- |
| `rating` | `Number` \| `String` | `true`    | `N/A`   | La calificación a mostrar. Se formatea a un decimal (ej: `4.0`). Si no es un número válido, muestra "-". |

#### Diseño y Temas

-   Utiliza el ícono `Star` de `lucide-vue-next`.
-   El color de la estrella es `text-amber-300`. El estilo es simple y está pensado para ser fácilmente anidable.

### `StarRating`

-   **Resumen**: Muestra una calificación visual mediante una fila de 5 estrellas, con la opción de mostrar un contador de reseñas.
-   **Contexto Visual**: Una serie de 5 íconos de estrella. Las estrellas activas se rellenan de color ámbar, mientras que las inactivas permanecen grises.

#### Ejemplo de Uso

```vue
<template>
  <StarRating :rating="4" :show-count="true" :review-count="128" />
</template>

<script setup>
import StarRating from '@/components/common/StarRating.vue';
</script>
```

#### Referencia del API

**Props**

| Nombre        | Tipo      | Requerido | Default | Descripción                                                                    |
| :------------ | :-------- | :-------- | :------ | :----------------------------------------------------------------------------- |
| `rating`      | `Number`  | `false`   | `0`     | El número de estrellas a rellenar (de 0 a 5).                                  |
| `showCount`   | `Boolean` | `false`   | `false` | Si es `true`, muestra el contador de reseñas.                                  |
| `reviewCount` | `Number`  | `false`   | `0`     | El número total de reseñas a mostrar junto a las estrellas (requiere `showCount`). |

#### Diseño y Temas

-   Utiliza íconos `Star` de `lucide-vue-next`.
-   El color de las estrellas activas es `text-amber-500` y el de las inactivas es `text-gray-300`.
-   El componente es puramente visual y no interactivo.

---

## Layout

### `Header`

-   **Resumen**: La barra de navegación principal de la aplicación, que incluye el logo, filtros de búsqueda y acciones de autenticación.
-   **Contexto Visual**: Una barra superior fija (`sticky`) con un fondo `amber-800`. Muestra el logo, un componente de filtros (`FilterDisplay`), y un botón de login o un menú desplegable de usuario.

#### Ejemplo de Uso

```vue
// En App.vue o un layout principal
<template>
  <Header
    :is-logged-in="isAuthenticated"
    :user-profile-image="userImage"
    :login-url="backendLoginUrl"
    @logout="handleLogout"
  />
  <router-view />
</template>

<script setup>
// ... lógica de autenticación
</script>
```

#### Referencia del API

**Props**

| Nombre             | Tipo      | Requerido | Default | Descripción                                                                                        |
| :----------------- | :-------- | :-------- | :------ | :------------------------------------------------------------------------------------------------- |
| `isLoggedIn`       | `Boolean` | `true`    | `N/A`   | Indica si el usuario está autenticado. Cambia entre el botón "Ingresar" y el menú de usuario.      |
| `userProfileImage` | `String`  | `false`   | `null`  | URL de la imagen de perfil del usuario. Si es `null`, usa un avatar por defecto.                   |
| `loginUrl`         | `String`  | `true`    | `N/A`   | La URL a la que se redirige al usuario para iniciar sesión.                                        |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                    |
| :---------------- | :-------------- | :----------------------------------------------------------------------------- |
| `logout`          | `undefined`     | Se dispara cuando el usuario hace clic en la opción "Cerrar Sesión" del menú desplegable. |

#### Diseño y Temas

-   El diseño es responsive. En móvil, los filtros se colapsan en un menú expandible.
-   El menú desplegable de usuario se cierra automáticamente al hacer clic fuera de él.
-   Utiliza íconos de `lucide-vue-next`.

### `SearchBar`

-   **Resumen**: Un campo de entrada de búsqueda con ícono, placeholder y un botón para limpiar el texto.
-   **Contexto Visual**: Un input redondeado con un ícono de lupa a la izquierda. Un botón "X" aparece a la derecha cuando hay texto.

#### Ejemplo de Uso

```vue
<template>
  <SearchBar v-model="searchTerm" @search="performSearch" />
</template>

<script setup>
import { ref } from 'vue';
import SearchBar from '@/components/layout/SearchBar.vue';

const searchTerm = ref('');
const performSearch = (query) => {
  console.log('Buscando:', query);
};
</script>
```

#### Referencia del API

**Props (v-model)**

| Nombre       | Tipo     | Requerido | Default | Descripción                                                            |
| :----------- | :------- | :-------- | :------ | :--------------------------------------------------------------------- |
| `modelValue` | `String` | `false`   | `""`    | El valor del campo de búsqueda, gestionado a través de `v-model`.      |

**Emits**

| Nombre del Evento     | Tipo de Payload | Descripción                                                              |
| :-------------------- | :-------------- | :----------------------------------------------------------------------- |
| `update:modelValue`   | `String`        | Emitido automáticamente por `v-model` cuando el texto cambia.            |
| `search`              | `String`        | Se dispara cuando el usuario presiona la tecla "Enter". El payload es el texto actual. |

#### Diseño y Temas

-   El estilo cambia en el estado `:focus` para resaltar el borde y el ícono.
-   El botón de limpiar (`X`) aparece y desaparece con una transición de opacidad y escala.

---

## Reseñas (Reviews)

### `CreateReviewModal`

-   **Resumen**: Un formulario integrado para que los usuarios escriban y envíen una nueva reseña para un sitio.
-   **Contexto Visual**: Un panel con fondo `amber-50` que contiene un sistema de calificación por estrellas interactivo, un área de texto y botones de acción. Muestra feedback dinámico (emojis, contador de caracteres).

#### Ejemplo de Uso

```vue
<template>
  <button @click="isModalOpen = true">Escribir Reseña</button>
  <CreateReviewModal
    :open="isModalOpen"
    :loading="isSubmitting"
    @submit="submitReview"
    @cancel="isModalOpen = false"
  />
</template>

<script setup>
// ...
const submitReview = (reviewData) => {
  // reviewData es { rating: Number, comment: String }
  // ... lógica para enviar al API
};
</script>
```

#### Referencia del API

**Props**

| Nombre          | Tipo      | Requerido | Default                          | Descripción                                                                                    |
| :-------------- | :-------- | :-------- | :------------------------------- | :--------------------------------------------------------------------------------------------- |
| `open`          | `Boolean` | `false`   | `false`                          | Controla si el formulario es visible.                                                          |
| `loading`       | `Boolean` | `false`   | `false`                          | Si es `true`, deshabilita el botón de envío y muestra un texto de "Enviando...".               |
| `initialReview` | `Object`  | `false`   | `{ rating: 5, comment: "" }`     | Valores iniciales para el formulario. Útil si se quiere pre-rellenar.                          |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                                             |
| :---------------- | :-------------- | :------------------------------------------------------------------------------------------------------ |
| `submit`          | `Object`        | Se dispara al hacer clic en "Enviar" si la validación pasa. El payload es `{ rating: Number, comment: String }`. |
| `cancel`          | `undefined`     | Se dispara al hacer clic en "Cancelar".                                                                 |

#### Diseño y Temas

-   Incluye validación de longitud mínima (`20`) y máxima (`1000`) para el comentario, mostrando feedback visual y textual.
-   El sistema de estrellas es interactivo al pasar el mouse (`hover`) y al hacer clic.
-   Un emoji animado en la parte superior cambia según la puntuación seleccionada.

### `EditReviewModal`

-   **Resumen**: Un diálogo modal que permite a los usuarios editar una reseña existente.
-   **Contexto Visual**: Un modal con fondo desenfocado, similar a `CreateReviewModal`, con campos pre-rellenados con los datos de la reseña a editar.

#### Ejemplo de Uso

```vue
<template>
  <EditReviewModal
    :show="isEditing"
    :review="reviewToEdit"
    @save="updateReview"
    @cancel="isEditing = false"
  />
</template>

<script setup>
// ...
const reviewToEdit = ref({ id: 1, rating: 4, comment: '...' });
const updateReview = (updatedData) => {
  // updatedData es { rating: Number, comment: String }
  // ... lógica para enviar al API
};
</script>
```

#### Referencia del API

**Props**

| Nombre   | Tipo      | Requerido | Default                        | Descripción                                                                                    |
| :------- | :-------- | :-------- | :----------------------------- | :--------------------------------------------------------------------------------------------- |
| `show`   | `Boolean` | `true`    | `N/A`                          | Controla la visibilidad del modal.                                                             |
| `review` | `Object`  | `false`   | `{ rating: 5, comment: "" }`   | El objeto de la reseña a editar. Sus valores se usan para inicializar el formulario.           |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                                             |
| :---------------- | :-------------- | :------------------------------------------------------------------------------------------------------ |
| `save`            | `Object`        | Se dispara al hacer clic en "Guardar cambios" si la validación pasa. El payload es `{ rating: Number, comment: String }`. |
| `cancel`          | `undefined`     | Se dispara al hacer clic en "Cancelar" o fuera del modal.                                               |

#### Diseño y Temas

-   La lógica de validación y feedback es idéntica a la de `CreateReviewModal`.
-   El estado del formulario se reinicia cada vez que la prop `review` cambia, permitiendo reutilizar el modal para editar diferentes reseñas.

### `ReviewList`

-   **Resumen**: Muestra una lista de reseñas de usuarios para un sitio, con un estado de vacío y un slot para acciones.
-   **Contexto Visual**: Una lista vertical de artículos. Cada uno muestra la calificación, fecha, comentario y autor de la reseña.

#### Ejemplo de Uso

```vue
<template>
  <ReviewList :reviews="siteReviews" :total-reviews="pagination.total">
    <template #actions="{ review }">
      <button v-if="canEdit(review)" @click="editReview(review)">Editar</button>
    </template>
  </ReviewList>
</template>

<script setup>
// ...
</script>
```

#### Referencia del API

**Props**

| Nombre         | Tipo     | Requerido | Default | Descripción                                                                    |
| :------------- | :------- | :-------- | :------ | :----------------------------------------------------------------------------- |
| `reviews`      | `Array`  | `false`   | `[]`    | Un array de objetos de reseña a mostrar.                                       |
| `totalReviews` | `Number` | `false`   | `0`     | El número total de reseñas disponibles (para el contador).                     |

**Slots**

| Nombre del Slot | Props (Scoped Props)  | Descripción del contenido esperado                                                                 |
| :-------------- | :-------------------- | :------------------------------------------------------------------------------------------------- |
| `actions`       | `{ review: Object }`  | Un área opcional debajo de cada reseña para colocar botones de acción (ej: Editar, Eliminar).      |

#### Diseño y Temas

-   Muestra un estado de "Aún no hay reseñas" si el array `reviews` está vacío.
-   Incluye un avatar simple con las iniciales del autor de la reseña.

### `UserOwnReview`

-   **Resumen**: Muestra la reseña del usuario actualmente autenticado, con botones de acción para editar y eliminar.
-   **Contexto Visual**: Una tarjeta destacada con fondo `amber-50`. Muestra el título "Tu reseña", botones de acción, estrellas, comentario y fecha.

#### Ejemplo de Uso

```vue
<template>
  <UserOwnReview
    v-if="myReview"
    :review="myReview"
    @edit="openEditModal"
    @delete="openDeleteModal"
  />
</template>

<script setup>
// ...
</script>
```

#### Referencia del API

**Props**

| Nombre   | Tipo     | Requerido | Default | Descripción                                                                    |
| :------- | :------- | :-------- | :------ | :----------------------------------------------------------------------------- |
| `review` | `Object` | `false`   | `null`  | El objeto de la reseña del usuario. Si es `null`, el componente no se renderiza. |

**Emits**

| Nombre del Evento | Tipo de Payload      | Descripción                                                                    |
| :---------------- | :------------------- | :----------------------------------------------------------------------------- |
| `edit`            | `Object`             | Se dispara al hacer clic en "Editar". El payload es el objeto completo de la reseña. |
| `delete`          | `Number` \| `String` | Se dispara al hacer clic en "Eliminar". El payload es el `id` de la reseña.    |

#### Diseño y Temas

-   Los botones de acción utilizan íconos `Pencil` y `Trash2` de `lucide-vue-next`.
-   El estilo está diseñado para resaltar esta reseña sobre las demás en la misma página.

---

## Sitios (Sites)

### `FilterDisplay`

-   **Resumen**: Un componente complejo que proporciona una interfaz completa para buscar y filtrar sitios históricos.
-   **Contexto Visual**: Combina una barra de búsqueda (`SearchBar`) con un botón de "Filtros" que despliega un panel con múltiples opciones (provincia, ciudad, año, etiquetas, etc.).

#### Ejemplo de Uso

```vue
// Usado principalmente en el Header y es autocontenido.
<template>
  <FilterDisplay />
</template>

<script setup>
import FilterDisplay from '@/components/sites/FilterDisplay.vue';
</script>
```

#### Referencia del API

-   **Props**: Ninguna.
-   **Emits**: Ninguno. El componente interactúa con la aplicación a través del enrutador de Vue (`vue-router`), actualizando los parámetros de consulta (query params) de la URL.

#### Lógica Interna

-   **Gestión de Estado**: Maneja un estado interno para los valores de los filtros (provincia, ciudad, texto, etc.).
-   **Fetching de Datos**: Al montarse, obtiene de la API la lista de provincias, ciudades y etiquetas disponibles para los filtros.
-   **Filtros en Cascada**: La selección de una provincia filtra automáticamente la lista de ciudades disponibles.
-   **Rango de Años**: Incluye un slider de rango para `yearFrom` y `yearTo` con lógica para asegurar la consistencia.
-   **Gestión de Etiquetas**: Permite al usuario seleccionar y añadir múltiples etiquetas a la búsqueda.
-   **Navegación**: Al hacer clic en "Buscar", construye un objeto de `query` y navega a la ruta `FilteredSites` con esos parámetros.
-   **Autenticación**: Muestra la opción "Mostrar solo favoritos" únicamente si el usuario está autenticado.

#### Diseño y Temas

-   El panel de filtros es un menú desplegable (`dropdown`) en escritorio y se posiciona de forma absoluta.
-   Es completamente responsive. En móvil, los botones y la barra de búsqueda se reorganizan.
-   Utiliza íconos de `lucide-vue-next` para mejorar la UX.

### `ListSites`

-   **Resumen**: Renderiza una cuadrícula de `SiteCard` y gestiona la paginación.
-   **Contexto Visual**: Una cuadrícula responsive de tarjetas de sitios, con un cabecero opcional (título y enlace "Ver todos") y un pie de página con controles de paginación.

#### Ejemplo de Uso

```vue
<template>
  <ListSites
    title="Sitios Populares"
    :data="sites"
    :page="currentPage"
    :total-pages="totalPages"
    view-all-link="/filter?sort=popular"
    @page-change="goToPage"
  />
</template>

<script setup>
// ...
</script>
```

#### Referencia del API

**Props**

| Nombre       | Tipo               | Requerido | Default | Descripción                                                                                        |
| :----------- | :----------------- | :-------- | :------ | :------------------------------------------------------------------------------------------------- |
| `title`      | `String`           | `false`   | `""`    | Título opcional que se muestra sobre la cuadrícula.                                                |
| `data`       | `Array`            | `false`   | `[]`    | Array de objetos de sitio a renderizar.                                                            |
| `viewAllLink`| `String` \| `Object` | `false`   | `null`  | Si se proporciona, muestra un enlace "Ver todos" que apunta a esta ruta.                           |
| `page`       | `Number`           | `false`   | `1`     | La página actual para la paginación.                                                               |
| `totalPages` | `Number`           | `false`   | `1`     | El número total de páginas. El paginador solo se muestra si es mayor que 1.                        |
| `isHomepage` | `Boolean`          | `false`   | `false` | Un flag que ajusta el número de columnas en la cuadrícula para la página de inicio (más columnas). |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                                             |
| :---------------- | :-------------- | :------------------------------------------------------------------------------------------------------ |
| `page-change`     | `Number`        | Se dispara cuando se hace clic en los botones de paginación "Anterior" o "Siguiente". El payload es el nuevo número de página. |

#### Diseño y Temas

-   La cuadrícula es responsive, ajustando el número de columnas (`grid-cols-*`) según el tamaño de la pantalla.
-   Muestra un estado de "No hay sitios disponibles" si el array `data` está vacío.

### `SiteCard`

-   **Resumen**: Una tarjeta de previsualización para un sitio histórico, que sirve como enlace a la página de detalle.
-   **Contexto Visual**: Una tarjeta vertical con una imagen de portada, calificación, título, ubicación, condición y etiquetas.

#### Ejemplo de Uso

```vue
<template>
  <SiteCard :site="siteData" :use-test-images="true" />
</template>

<script setup>
import SiteCard from '@/components/sites/SiteCard.vue';
const siteData = ref({ /* ... objeto del sitio ... */ });
</script>
```

#### Referencia del API

**Props**

| Nombre          | Tipo      | Requerido | Default | Descripción                                                                                                |
| :-------------- | :-------- | :-------- | :------ | :--------------------------------------------------------------------------------------------------------- |
| `site`          | `Object`  | `true`    | `N/A`   | El objeto de datos del sitio.                                                                              |
| `useTestImages` | `Boolean` | `false`   | `false` | Si es `true` y el sitio no tiene imagen de portada, usa una imagen de placeholder de `picsum.photos`.      |

#### Diseño y Temas

-   Toda la tarjeta es un `router-link` a la página de detalle del sitio.
-   La imagen de portada tiene un efecto de zoom al pasar el mouse (`group-hover:scale-110`).
-   Si el sitio tiene muchas etiquetas, muestra un máximo de 5 y luego un contador `+N`.
-   Si no hay imagen disponible, muestra un ícono de placeholder.

### `SiteMap`

-   **Resumen**: Un componente de mapa interactivo que muestra la ubicación de sitios históricos utilizando Leaflet.js.
-   **Contexto Visual**: Un mapa renderizado dentro de un contenedor. Muestra marcadores para cada sitio y opcionalmente un círculo de selección.

#### Ejemplo de Uso

```vue
<template>
  <SiteMap
    :sites="sitesOnMap"
    :lat="centerLat"
    :lon="centerLon"
    :click-enable="true"
    @map-click="onMapClick"
  />
</template>

<script setup>
// ...
</script>
```

#### Referencia del API

**Props**

| Nombre             | Tipo      | Requerido | Default     | Descripción                                                                                                |
| :----------------- | :-------- | :-------- | :---------- | :--------------------------------------------------------------------------------------------------------- |
| `sites`            | `Array`   | `true`    | `N/A`       | Array de objetos de sitio. Cada sitio con `lat` y `lon` se mostrará como un marcador.                      |
| `clickEnable`      | `Boolean` | `false`   | `false`     | Si es `true`, el mapa emitirá un evento al hacer clic en él.                                                |
| `clickRadius`      | `Number`  | `false`   | `1100`      | Radio en metros del círculo de selección que se dibuja al hacer clic.                                      |
| `clickCircleColor` | `String`  | `false`   | `"#e17100"` | Color del círculo de selección.                                                                            |
| `lat`              | `Number`  | `false`   | `null`      | Latitud para centrar el mapa y dibujar un círculo de selección inicial.                                    |
| `lon`              | `Number`  | `false`   | `null`      | Longitud para centrar el mapa y dibujar un círculo de selección inicial.                                   |

**Emits**

| Nombre del Evento | Tipo de Payload | Descripción                                                                                             |
| :---------------- | :-------------- | :------------------------------------------------------------------------------------------------------ |
| `mapClick`        | `L.LatLng`      | Se dispara al hacer clic en el mapa si `clickEnable` es `true`. El payload es un objeto LatLng de Leaflet. |

#### Lógica Interna

-   **Integración con Leaflet**: Envuelve la librería Leaflet.js, gestionando la inicialización y destrucción del mapa en el ciclo de vida de Vue.
-   **Capas**: Utiliza la capa de teselas de ArgenMap (IGN) como mapa base.
-   **Ajuste de Vista Automático**: La vista del mapa (`zoom` y `center`) se ajusta automáticamente para encuadrar los marcadores proporcionados. Si se pasan `lat` y `lon`, se centra en ese punto.
-   **Reactividad**: Observa cambios en las props `sites`, `lat` y `lon` para redibujar marcadores, círculos y ajustar la vista dinámicamente.

---

## Usuario (User)

### `UserFavorites`

-   **Resumen**: Muestra una lista paginada de los sitios que el usuario ha marcado como favoritos.
-   **Contexto Visual**: Una sección con título que contiene una cuadrícula de `SiteCard` y controles de paginación.

#### Ejemplo de Uso

Usado como una pestaña dentro de la vista `UserProfile`.

#### Referencia del API

-   **Props**: Ninguna.
-   **Emits**: Ninguno.
-   **Lógica Interna**:
    -   **Fetching de Datos**: Al montarse, llama al endpoint `/me/favorites` para obtener la primera página de favoritos.
    -   **Paginación**: Maneja la lógica para cambiar de página, volviendo a llamar a la API con el número de página correspondiente.
    -   **Ordenamiento**: Permite al usuario ordenar los resultados por fecha (ascendente o descendente).
    -   **Estados**: Muestra estados de carga, error y vacío.

#### Diseño y Temas

-   Compone `SiteCard` para mostrar cada sitio favorito.
-   El diseño es autocontenido dentro de una tarjeta con cabecera y pie de página para la paginación.

### `UserProfileCard`

-   **Resumen**: Una tarjeta de presentación que muestra la información básica del perfil de un usuario.
-   **Contexto Visual**: Una tarjeta con el avatar del usuario, nombre completo, email y fecha de registro.

#### Ejemplo de Uso

```vue
<template>
  <UserProfileCard :data="userData" />
</template>

<script setup>
import UserProfileCard from '@/components/user/UserProfileCard.vue';
const userData = ref({ /* ... datos del perfil ... */ });
</script>
```

#### Referencia del API

**Props**

| Nombre | Tipo     | Requerido | Default | Descripción                                                                                                |
| :----- | :------- | :-------- | :------ | :--------------------------------------------------------------------------------------------------------- |
| `data` | `Object` | `true`    | `N/A`   | Objeto con los datos del perfil del usuario (`picture`, `name`, `surname`, `email`, `created_at`).         |

#### Diseño y Temas

-   El avatar es una imagen redonda con un borde.
-   El formato de la fecha de registro se simplifica para mostrar solo `YYYY-MM-DD`.

### `UserReviewsTabs`

-   **Resumen**: Muestra una lista paginada de todas las reseñas escritas por el usuario, indicando su estado (aprobada, pendiente, etc.).
-   **Contexto Visual**: Una lista de reseñas, donde cada item muestra el nombre del sitio, la calificación, el comentario y un badge de estado.

#### Ejemplo de Uso

Usado como una pestaña dentro de la vista `UserProfile`.

#### Referencia del API

-   **Props**: Ninguna.
-   **Emits**: Ninguno.
-   **Lógica Interna**:
    -   **Fetching de Datos**: Llama al endpoint `/me/reviews` para obtener las reseñas del usuario.
    -   **Paginación y Ordenamiento**: Similar a `UserFavorites`, maneja paginación y orden por fecha.
    -   **Estado de Reseña**: Incluye una función (`getStatusBadgeClass`) que asigna una clase de color diferente al badge de estado (`APROBADA`, `PENDIENTE`, `RECHAZADA`).
    -   **Estados**: Muestra estados de carga, error y vacío.

#### Diseño y Temas

-   El diseño es una lista vertical con divisiones entre elementos.
-   Los badges de estado usan colores semánticos (verde, azul, rojo) para una rápida identificación visual.
