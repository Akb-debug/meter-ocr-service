import numpy as np
from fastapi import HTTPException
from app.schemas import AnomalyRequest, AnomalyResult, AnomalyItem


class AnomalyDetector:

    def calculate_z_scores(
        self, consumptions: list[float]
    ) -> tuple[float, float, list[float]]:
        arr = np.array(consumptions, dtype=float)
        mean = float(np.mean(arr))
        std = float(np.std(arr, ddof=0))
        if std == 0.0:
            return mean, std, [0.0] * len(consumptions)
        z_scores = [(c - mean) / std for c in consumptions]
        return mean, std, z_scores

    def detect(self, request: AnomalyRequest) -> AnomalyResult:
        valid_readings = [r for r in request.readings if r.consumption is not None]

        for r in valid_readings:
            if r.consumption < 0:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"Consommation négative détectée ({r.consumption}) "
                        f"à {r.timestamp.isoformat()}. "
                        "Les valeurs de consommation doivent être positives ou nulles."
                    ),
                )

        sorted_readings = sorted(valid_readings, key=lambda r: r.timestamp)

        if len(sorted_readings) < 5:
            return AnomalyResult(
                meter_id=request.meter_id,
                status="insufficient_data",
                message="Au moins 5 relevés sont nécessaires pour analyser la consommation",
                readings_analyzed=0,
                anomalies_found=0,
                anomalies=[],
                last_reading_is_anomaly=False,
            )

        consumptions = [r.consumption for r in sorted_readings]
        mean, std, z_scores = self.calculate_z_scores(consumptions)

        threshold = request.threshold
        anomalies: list[AnomalyItem] = []

        for i, (reading, zscore) in enumerate(zip(sorted_readings, z_scores)):
            abs_z = abs(zscore)
            if abs_z > threshold:
                severity = "danger" if abs_z >= 3.5 else "warning"
                anomalies.append(
                    AnomalyItem(
                        index=i,
                        timestamp=reading.timestamp,
                        consumption=reading.consumption,
                        zscore=round(zscore, 4),
                        severity=severity,
                    )
                )

        last_index = len(sorted_readings) - 1
        last_reading_is_anomaly = any(a.index == last_index for a in anomalies)

        return AnomalyResult(
            meter_id=request.meter_id,
            status="analyzed",
            message="Analyse terminée",
            readings_analyzed=len(sorted_readings),
            mean_consumption=round(mean, 4),
            std_consumption=round(std, 4),
            threshold_used=threshold,
            anomalies_found=len(anomalies),
            anomalies=anomalies,
            last_reading_is_anomaly=last_reading_is_anomaly,
        )
