
package com.neurolab.backend;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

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
}
