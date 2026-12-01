
package com.neurolab.backend;

import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@RestController
@RequestMapping("/api/python")
public class PythonController {

    private final PythonService pythonService;

    public PythonController(PythonService pythonService) {
        this.pythonService = pythonService;
    }

    @GetMapping("/health")
    public String pythonHealth() {
        return pythonService.getPythonHealth();
    }

    @GetMapping("/profile")
    public String pythonProfile() {
        return pythonService.getPythonProfile();
    }

    @PostMapping(
        value = "/profile",
        consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public String uploadAndProfile(
            @RequestParam("file") MultipartFile file)
            throws IOException {

        return pythonService.uploadAndProfile(file);
    }

    // Interactive dataset cleaning endpoint.
    @PostMapping(
        value = "/clean",
        consumes = MediaType.MULTIPART_FORM_DATA_VALUE
    )
    public String cleanDataset(

            @RequestParam("file") MultipartFile file,

            @RequestParam(defaultValue = "false")
            boolean replaceMissing,

            @RequestParam(defaultValue = "false")
            boolean removeMissing,

            @RequestParam(defaultValue = "false")
            boolean removeDuplicates,

            @RequestParam(defaultValue = "false")
            boolean standardise

    ) throws IOException {

        return pythonService.cleanDataset(
                file,
                replaceMissing,
                removeMissing,
                removeDuplicates,
                standardise
        );
    }
}
