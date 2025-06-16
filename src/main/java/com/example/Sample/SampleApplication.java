package com.example.Sample;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication//auto C,comp
public class SampleApplication {

	public static void main(String[] args) {
		ConfigurableApplicationContext context = SpringApplication.run(SampleApplication.class, args);

		// Getting a bean manually
		Bike bike = context.getBean(Bike.class);
		Bike bike1 = context.getBean(Bike.class);
	}

}
