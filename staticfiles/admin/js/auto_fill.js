document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("select[name$='producto']").forEach(function (select) {
        select.addEventListener("change", function () {
            var productId = this.value;
            var precioInput = this.closest("tr").querySelector("input[name$='precio_unitario']");

            if (productId) {
                fetch(`/admin/get_product_price/?product_id=${productId}`)
                    .then(response => response.json())
                    .then(data => {
                        if (data.precio_unitario !== undefined) {
                            precioInput.value = data.precio_unitario;
                        } else {
                            precioInput.value = "";
                        }
                    })
                    .catch(error => console.error("Error al obtener el precio:", error));
            } else {
                precioInput.value = "";
            }
        });
    });
});
