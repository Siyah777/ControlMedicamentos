document.addEventListener('DOMContentLoaded', function() {
    const productoSelect = document.getElementById('producto');
    const precioUnitarioInput = document.getElementById('precio_unitario');

    productoSelect.addEventListener('change', function() {
        const productoId = productoSelect.value;  // Obtener el id del producto seleccionado

        if (productoId) {
            // Realizar la solicitud GET a la URL que obtiene el precio
            fetch(`/ventas/obtener_precio/?id=${productoId}`)
                .then(response => response.json())
                .then(data => {
                    if (data.precio_unitario) {
                        // Si el precio es encontrado, actualizar el campo de precio
                        precioUnitarioInput.value = data.precio_unitario;
                    } else {
                        alert('No se pudo obtener el precio del producto.');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Hubo un error al obtener el precio.');
                });
        }
    });
});

