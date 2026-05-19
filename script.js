fetch("https://alerta-san-miguel.onrender.com/api/temperaturas")
  .then(res => res.json())
  .then(data => {
    // Gráfica de temperaturas
    new Chart(document.getElementById("graficaTemperaturas"), {
      type: "line",
      data: {
        labels: data.fechas,
        datasets: [{
          label: "Temperatura Máxima (°C)",
          data: data.temperaturas,
          borderColor: "red",
          fill: false
        }]
      },
      options: {
        plugins: {
          title: {
            display: true,
            text: "Temperaturas Diarias"
          }
        }
      }
    });

    // Promedio mensual
    const meses = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"];
    const promedio = {};
    data.fechas.forEach((f,i) => {
      const mes = new Date(f).getMonth();
      if(!promedio[mes]) promedio[mes] = [];
      promedio[mes].push(data.temperaturas[i]);
    });
    const valores = Object.values(promedio).map(arr => arr.reduce((a,b)=>a+b,0)/arr.length);

    new Chart(document.getElementById("graficaPromedio"), {
      type: "bar",
      data: {
        labels: meses.slice(0,valores.length),
        datasets: [{
          label: "Promedio Mensual (°C)",
          data: valores,
          backgroundColor: "orange"
        }]
      }
    });

    // Alertas
    const lista = document.getElementById("listaAlertas");
    data.alertas.forEach((a,i) => {
      if(a !== "NORMAL"){ // solo mostrar precaución y extrema
        const li = document.createElement("li");
        li.textContent = `${a} - ${data.temperaturas[i]}°C`;
        lista.appendChild(li);
      }
    });
  });
