
package com.neurolab.backend;

import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

@Service
public class PythonService {

    private final RestClient restClient;

    public PythonService() {

        this.restClient = RestClient.builder()
                .baseUrl("http://localhost:5000")
                .build();
    }

    public String getPythonHealth() {

        return restClient.get()
                .uri("/api/health")
                .retrieve()
                .body(String.class);
    }

    public String getPythonProfile() {

        return restClient.get()
                .uri("/api/profile")
                .retrieve()
                .body(String.class);
    }
}
