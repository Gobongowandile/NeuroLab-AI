
package com.neurolab.backend;

import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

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

    public String uploadAndProfile(MultipartFile file)
            throws IOException {

        ByteArrayResource fileResource =
                new ByteArrayResource(file.getBytes()) {

                    @Override
                    public String getFilename() {
                        return file.getOriginalFilename();
                    }
                };

        MultiValueMap<String, Object> body =
                new LinkedMultiValueMap<>();

        body.add("file", fileResource);

        return restClient.post()
                .uri("/api/profile")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(body)
                .retrieve()
                .body(String.class);
    }
}
